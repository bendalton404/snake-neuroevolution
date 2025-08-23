"""
Relu.forward: 
    activation layer for the Network, performs the Relu calculation to introduce non-linearity

DenseLayer.setParametersFromGene:
    takes a section (gene) of a chromosome from the genetic algorithm
    splits the gene into weights and biases and reshapes the 1D gene into the correct shape for calculations in the network
DenseLayer.forward: 
    performs the standard forward pass calculation for the network

Network.setChromosome:
    takes a chromosome from the genetic algorithm
    splits the chromosome into genes, and loads the genes into the network's DenseLayers
Network.forward:
    [ requires the network to have set a chromosome beforehand ]
    takes inputs from the genetic algorithm's fitness evaluation function
    performs a forward pass through the network
    returns the result as a onehot tuple
"""


import numpy as np


class Relu:
    def forward(self, inputs: np.array) -> np.array:
        return np.maximum(inputs, 0)
    

class DenseLayer:
    def __init__(self, numInputs: int, numOutputs: int) -> None:
        self.shapeWeights = (numInputs, numOutputs)
        self.shapeBiases = (numOutputs,)
        self.totalWeights = numInputs * numOutputs
        self.totalBiases = numOutputs
        self.totalParameters = self.totalWeights + self.totalBiases
        self.weights = None
        self.biases = None


    def setParametersFromGene(self, gene: np.array) -> None: 
        if len(gene) != self.totalParameters:
            raise Exception("Gene length does not match total parameters of this layer")
        
        self.weights = np.reshape(gene[:self.totalWeights], self.shapeWeights)
        self.biases = np.reshape(gene[self.totalWeights:], self.shapeBiases)


    def forward(self, inputs: np.array) -> np.array:
        return inputs @ self.weights + self.biases



class Network:
    def __init__(self, dimensions: tuple) -> None:
        self.dimensions = dimensions
        self.activationLayer = Relu()
        self.denseLayers = [DenseLayer(dimensions[i-1], dimensions[i]) for i in range(1, len(dimensions))]
        self.totalParameters = sum(layer.totalParameters for layer in self.denseLayers)


    def setChromosome(self, chromosome: list[float]) -> None:
        chromosomeIndex = 0
        for denseLayer in self.denseLayers:
            layerParams = denseLayer.totalParameters
            gene = chromosome[chromosomeIndex: chromosomeIndex + layerParams]
            denseLayer.setParametersFromGene(gene)
            chromosomeIndex += layerParams
        if chromosomeIndex != len(chromosome):
            raise Exception("Chromosome end not reached: check DenseLayer.setParametersFromGene")


    def forward(self, inputs: tuple[float]) -> tuple[int]:
        outputs = np.array(inputs)
        for i in range(len(self.denseLayers)-1):
            outputs = self.denseLayers[i].forward(outputs)
            outputs = self.activationLayer.forward(outputs)
        outputs = self.denseLayers[-1].forward(outputs)
        
        maxIndex = np.argmax(outputs)
        return tuple(1 if i == maxIndex else 0 for i in range(len(outputs)))
