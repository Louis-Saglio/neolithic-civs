import * as filters from "simulation/ai/common-api/filters.js";
import { ResourcesManager } from "simulation/ai/common-api/resources.js";
import { aiWarn } from "simulation/ai/common-api/utils.js";
// NEOLITHIC
import { houseSoldierVersion, houseWorkerVersion, isNeolithicCiv, isUpgradingHouse } from "simulation/ai/petra/neolithic.js";
import { QueuePlan } from "simulation/ai/petra/queueplan.js";
import { Worker } from "simulation/ai/petra/worker.js";

export function TrainingPlan(gameState, type, metadata, number = 1, maxMerge = 5)
{
	if (!QueuePlan.call(this, gameState, type, metadata))
	{
		aiWarn(" Plan training " + type + " canceled");
		return false;
	}

	// Refine the estimated cost and add pop cost
	const trainers = this.getBestTrainers(gameState);
	const trainer = trainers ? trainers[0] : undefined;
	this.cost = new ResourcesManager(this.template.cost(trainer), +this.template._template.Cost.Population);

	this.category = "unit";
	this.number = number;
	this.maxMerge = maxMerge;

	return true;
}

TrainingPlan.prototype = Object.create(QueuePlan.prototype);

TrainingPlan.prototype.canStart = function(gameState)
{
	this.trainers = this.getBestTrainers(gameState);
	// NEOLITHIC: a rank technology makes every trainer of a soldier train its
	// promoted template instead; a plan queued for the lower rank would never
	// find a trainer and would block its queue: it trains the new rank.
	if (!this.trainers && isNeolithicCiv(gameState) && this.followPromotion(gameState))
		this.trainers = this.getBestTrainers(gameState);
	if (!this.trainers)
		return false;
	this.cost = new ResourcesManager(this.template.cost(this.trainers[0]), +this.template._template.Cost.Population);
	return true;
};

/**
 * NEOLITHIC: retargets the plan to the first promoted template of its unit
 * that one of our buildings trains; false when none does.
 */
TrainingPlan.prototype.followPromotion = function(gameState)
{
	let type = this.type;
	for (let step = 0; step < 3; ++step)
	{
		type = gameState.getTemplate(type)?.get("Promotion/Entity");
		if (!type)
			return false;
		if (gameState.findTrainers(type).hasEntities())
		{
			this.type = type;
			this.template = gameState.getTemplate(type);
			return true;
		}
	}
	return false;
};

TrainingPlan.prototype.getBestTrainers = function(gameState)
{
	if (this.metadata && this.metadata.trainer)
	{
		const trainer = gameState.getEntityById(this.metadata.trainer);
		if (trainer)
			return [trainer];
	}

	let allTrainers = gameState.findTrainers(this.type);
	if (this.metadata && this.metadata.sea)
		allTrainers = allTrainers.filter(filters.byMetadata(PlayerID, "sea", this.metadata.sea));
	if (this.metadata && this.metadata.base)
		allTrainers = allTrainers.filter(filters.byMetadata(PlayerID, "base", this.metadata.base));
	if (!allTrainers || !allTrainers.hasEntities())
		return undefined;
	// NEOLITHIC: a house being upgraded refuses to train (the order is lost).
	if (isNeolithicCiv(gameState))
	{
		const ready = allTrainers.filter(ent => !isUpgradingHouse(gameState, ent));
		if (ready.hasEntities())
			allTrainers = ready;
	}

	// Keep only trainers with smallest cost
	let costMin = Math.min();
	let trainers;
	for (const ent of allTrainers.values())
	{
		const cost = this.template.costSum(ent);
		if (cost === costMin)
			trainers.push(ent);
		else if (cost < costMin)
		{
			costMin = cost;
			trainers = [ent];
		}
	}
	return trainers;
};

TrainingPlan.prototype.start = function(gameState)
{
	if (this.metadata && this.metadata.trainer)
	{
		const metadata = {};
		for (const key in this.metadata)
			if (key !== "trainer")
				metadata[key] = this.metadata[key];
		this.metadata = metadata;
	}

	if (this.trainers.length > 1)
	{
		let wantedIndex;
		if (this.metadata && this.metadata.index)
			wantedIndex = this.metadata.index;
		const workerUnit = this.metadata && this.metadata.role &&
			this.metadata.role === Worker.ROLE_WORKER;
		const supportUnit = this.template.hasClass("Support");
		this.trainers.sort(function(a, b) {
			// Prefer training buildings with short queues
			let aa = a.trainingQueueTime();
			let bb = b.trainingQueueTime();
			// Give priority to support units in the cc
			if (a.hasClass("Civic") && !supportUnit)
				aa += 10;
			if (b.hasClass("Civic") && !supportUnit)
				bb += 10;
			// And support units should not be too near to dangerous place
			// NEOLITHIC: a mobile trainer (the Yamnaya Tilt wagon) may be
			// garrisoned, without a position.
			if (supportUnit)
			{
				if (a.position() && gameState.ai.HQ.isNearInvadingArmy(a.position()))
					aa += 50;
				if (b.position() && gameState.ai.HQ.isNearInvadingArmy(b.position()))
					bb += 50;
			}
			// Give also priority to buildings with the right accessibility
			const aBase = a.getMetadata(PlayerID, "base");
			const bBase = b.getMetadata(PlayerID, "base");
			if (wantedIndex)
			{
				if (!aBase || gameState.ai.HQ.getBaseByID(aBase).accessIndex != wantedIndex)
					aa += 30;
				if (!bBase || gameState.ai.HQ.getBaseByID(bBase).accessIndex != wantedIndex)
					bb += 30;
			}
			// Then, if workers, small preference for bases with less workers
			if (workerUnit && aBase && bBase && aBase != bBase)
			{
				const apop = gameState.ai.HQ.getBaseByID(aBase).workers.length;
				const bpop = gameState.ai.HQ.getBaseByID(bBase).workers.length;
				if (apop > bpop)
					aa++;
				else if (bpop > apop)
					bb++;
			}
			return aa - bb;
		});
	}

	if (this.metadata && this.metadata.base !== undefined && this.metadata.base === 0)
		this.metadata.base = this.trainers[0].getMetadata(PlayerID, "base");
	// NEOLITHIC: the mod's trainers give no batch discount (houses train one
	// unit at a time), so a batch is spread over the free trainers, one unit each.
	// Where houses train a slower version of the soldier, idle trainers come
	// first, then idle houses (one unit each), then the trainers again.
	const houseType = isNeolithicCiv(gameState) && houseSoldierVersion(gameState, this.type);
	const workerHouseType = isNeolithicCiv(gameState) && houseWorkerVersion(gameState, this.type);
	if (workerHouseType && this.number > 0)
	{
		// Workers trained in houses as well (Cardial Family farms): one to
		// each idle house, the rest as one batch at the best trainer, which
		// keeps its batch discount.
		// Houses list it before its technology: the engine would refuse the order.
		const civ = gameState.getPlayerCiv();
		let left = this.number;
		if (gameState.getTemplate(workerHouseType)?.available(gameState))
			for (const house of gameState.findTrainers(workerHouseType).values())
				if (left > 0 && !house.trainingQueueTime() && !isUpgradingHouse(gameState, house) && left--)
					house.train(civ, workerHouseType, 1, this.metadata);
		if (left > 0)
			this.trainers[0].train(civ, this.type, left, this.metadata);
	}
	else if (houseType && this.number > 0)
	{
		const civ = gameState.getPlayerCiv();
		const idle = ent => !ent.trainingQueueTime();
		const idleTrainers = this.trainers.filter(idle);
		const idleHouses = [...gameState.findTrainers(houseType).values()].filter(house => idle(house) &&
			!isUpgradingHouse(gameState, house));
		let left = this.number;
		for (const trainer of idleTrainers)
			if (left > 0 && left--)
				trainer.train(civ, this.type, 1, this.metadata);
		for (const house of idleHouses)
			if (left > 0 && left--)
				house.train(civ, houseType, 1, this.metadata);
		for (let i = 0; left > 0; ++i, --left)
			this.trainers[i % this.trainers.length].train(civ, this.type, 1, this.metadata);
	}
	else if (isNeolithicCiv(gameState) && this.trainers.length > 1 && this.number > 1)
	{
		for (let i = 0; i < this.number; ++i)
			this.trainers[i % this.trainers.length].train(gameState.getPlayerCiv(), this.type, 1, this.metadata);
	}
	else
		this.trainers[0].train(gameState.getPlayerCiv(), this.type, this.number, this.metadata);

	this.onStart(gameState);
};

TrainingPlan.prototype.addItem = function(amount = 1)
{
	this.number += amount;
};

TrainingPlan.prototype.Serialize = function()
{
	return {
		"category": this.category,
		"type": this.type,
		"ID": this.ID,
		"metadata": this.metadata,
		"cost": this.cost.Serialize(),
		"number": this.number,
		"maxMerge": this.maxMerge
	};
};

TrainingPlan.prototype.Deserialize = function(gameState, data)
{
	for (const key in data)
		this[key] = data[key];

	this.cost = new ResourcesManager();
	this.cost.Deserialize(data.cost);
};
