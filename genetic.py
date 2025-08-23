"""
Agent: wrapper class to link a chromosome with its fitness

NeuroEvolver.initPopulation: 
    initializes the population by drawing values from the standard normal distribution
NeuroEvolver.sortPopulationByFitness: 
    sorts the population by fitness in descending order
NeuroEvolver.selectElite:
    [ population must be sorted by fitness in descending order ]
    fetches the elite chromosomes from the current population
NeuroEvolver.selectParentsForCross:
    gives each chromosome an chance of being a parent proportional to its fitness
    chromosomes can be selected to be a parent multiple times
    returns a list of indices, where the index points to an Agent in the population
NeuroEvolver.cross:
    randomly pairs parent chromosomes together
    performs a midpoint crossover on the chromosomes to create 2 child chromosomes
    returns a list of Agents to be part of the new population
NeuroEvolver.mutate:
    randomly mutates every chromosome in the new population according to the current learning rate
NeuroEvolver.displayMetrics:
    displays performance data about the current population to the CLI
    shows the top performer playing Snake if showSnakeOnMetrics is True
NeuroEvolver.evolve:
    contains the generation loop
    constructs the new population
    evaluates each chromosomes fitness
    sorts by fitness
    saves the best chromosome in the final generation to a pickle file
"""


from random import random, randint
from time import sleep
from network import Network
from game import SnakeGame
import numpy as np, pickle


NETWORK_CLASS = Network
NETWORK_STRUCTURE = (12,6,6,4)
FITNESS_FUNCTION = SnakeGame.neuralNetworkLoop


class Agent:
    def __init__(self, chromosome: list[float]) -> None:
        self.chromosome = chromosome
        self.fitness = 1



class NeuroEvolver:
    def __init__(self, network: Network, 
                 fitnessFunction: callable, 
                 generationCount: int = 500, 
                 populationCount: int = 200, 
                 mutateProbability: float = 0.05, 
                 learnRate: float = 0.3, 
                 learnRateDecay: float = 0.001, 
                 crossProportion: float = 0.9, 
                 eliteProportion: float = 0.1, 
                 showMetricsInterval: int = 100,
                 showSnakeOnMetrics: bool = True):
        
        if crossProportion + eliteProportion != 1:
            raise Exception("Unstable population size: crossover proportion + elite proportion != 1")

        self.network = network
        self.fitnessFunction = fitnessFunction
        self.generationCount = generationCount
        self.populationCount = populationCount
        self.mutateProbability = mutateProbability
        self.learnRate = learnRate
        self.learnRateDecay = learnRateDecay
        self.crossCount = int(crossProportion * populationCount)
        self.eliteCount = int(eliteProportion * populationCount)
        self.showMetricsInterval = min(showMetricsInterval, generationCount)
        self.showSnakeOnMetrics = showSnakeOnMetrics
        self.initPopulation()


    def initPopulation(self) -> None:
        totalParameters = self.network.totalParameters
        self.population = []
        for i in range(self.populationCount):
            chromosome = [np.random.normal(0, 1) for j in range(totalParameters)]
            self.population.append(Agent(chromosome))


    def sortPopulationByFitness(self) -> None:
        self.population = sorted(self.population, key=lambda agent: agent.fitness, reverse=True)


    def selectElite(self) -> list[Agent]:
        return self.population[:self.eliteCount]



    def selectParentsForCross(self) -> list[int]: 
        populationFitness = sum(agent.fitness for agent in self.population)
        cumulProbabilities, cumulProbability = [], 0
        for agent in self.population:
            agentProbability = agent.fitness / populationFitness
            cumulProbability += agentProbability
            cumulProbabilities.append(cumulProbability)
        parentAgentIndices = []
        while len(parentAgentIndices) < self.crossCount:
            threshold = random()
            for i, cp in enumerate(cumulProbabilities):
                if threshold <= cp:
                    parentAgentIndices.append(i)
                    break
             
        return parentAgentIndices


    def cross(self, parentAgentIndices: list[int]) -> list[Agent]:
        newAgents = []
        while len(parentAgentIndices) > 0:
            parent1Index = parentAgentIndices[0]
            parent1 = self.population[parent1Index]
            parentAgentIndices.pop(0)
            if len(parentAgentIndices) == 0:
                newAgents.append(parent1)
            else:
                parent2Index = randint(0, len(parentAgentIndices)-1)
                parent2 = self.population[parent2Index]
                parentAgentIndices.pop(parent2Index)
                middleGene = len(parent1.chromosome) // 2
                childAgent1Chromosome = parent1.chromosome[:middleGene] + parent2.chromosome[middleGene:]
                childAgent2Chromosome = parent2.chromosome[:middleGene] + parent1.chromosome[middleGene:]
                childAgent1 = Agent(childAgent1Chromosome)
                childAgent2 = Agent(childAgent2Chromosome)
                newAgents.append(childAgent1)
                newAgents.append(childAgent2)
        return newAgents
    

    def mutate(self, newPopulation: list[Agent], learnRate: float) -> None:
        for agent in newPopulation:
            for gene in range(len(agent.chromosome)):
                if random() < self.mutateProbability:
                    agent.chromosome[gene] += np.random.normal(0, learnRate)



    def displayMetrics(self) -> None:
        if self.showSnakeOnMetrics:
            self.network.setChromosome(self.population[0].chromosome)
            self.fitnessFunction(self.network, True)
        
        avgPopulation = sum(agent.fitness for agent in self.population) / self.populationCount
        avgTop10 = sum(agent.fitness for agent in self.population[:10]) / 10
        top1 = self.population[0].fitness
        print("average population fitness: ", avgPopulation)
        print("average top 10 fitness: ", avgTop10)
        print("top 1 fitness: ", top1)
        sleep(3)


    def evolve(self) -> list[float]:
        learnRate = self.learnRate

        for genNumber in range(1, self.generationCount+1):
            print("generation: ", genNumber)

            parentAgentIndices = self.selectParentsForCross()
            newPopulation = self.cross(parentAgentIndices)
            newPopulation += self.selectElite()
            self.mutate(newPopulation, learnRate)

            for agent in newPopulation:
                self.network.setChromosome(agent.chromosome)
                agent.fitness = self.fitnessFunction(self.network, False)

            self.population = newPopulation
            self.sortPopulationByFitness()

            learnRate *= (1 - self.learnRateDecay)

            if genNumber % self.showMetricsInterval == 0:
                self.displayMetrics()
        
        bestChromosome = self.population[0].chromosome
        with open("chromosomes.pkl", "wb") as f:
            pickle.dump(bestChromosome, f)
        return bestChromosome



if __name__ == "__main__":
    playingChromosome = bool(int(input("Evolve = 0 | Play chromosome = 1 | Choice = ")))
    network = NETWORK_CLASS(NETWORK_STRUCTURE)

    if playingChromosome:
        try:
            with open("chromosomes.pkl", "rb") as f:
                chromosome = pickle.load(f)
                network.setChromosome(chromosome)
                FITNESS_FUNCTION(network, True)
        except FileNotFoundError:
            print("Could not find a chromosome to load. Try evolving one instead.")
    else:
        evolver = NeuroEvolver(network=network, fitnessFunction=FITNESS_FUNCTION)
        evolver.evolve()