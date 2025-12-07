import random
from Graph import Graph

class Pedido:

    def __init__(self):
       self.origem=""
       self.destino=""
       self.numPassageiros=0
       self.horario=""
       self.esperaMax=0
       self.esperaAtual=0
       self.prioridade=""
       self.carro=""
  
    def __str__(self):
        return ("Origem: " + self.origem +
               "\nDestino: "+self.destino+
               "\nNúmero de Passageiros: "+ str(self.numPassageiros) +
               "\nHorario: "+self.horario +
               "\nPeriodo de espera máxima: "+str(self.esperaMax//60)+"m:"+str(self.esperaMax % 60)+"s"
               "\nPrioridade: "+self.prioridade+
               "\nCarro: "+self.carro)
    
    def __repr__(self):
        return ("Origem: " + self.origem +
               "\nDestino: "+self.destino+
               "\nNúmero de Passageiros: "+ str(self.numPassageiros) +
               "\nHorario: "+self.horario +
               "\nPeriodo de espera máxima: "+str(self.esperaMax//60)+"m:"+str(self.esperaMax % 60)+"s"+
               "\nPeriodo de espera atual: "+str(self.esperaAtual//60)+"m:"+str(self.esperaAtual % 60)+"s"+
               "\nPrioridade: "+self.prioridade+
               "\nCarro: "+self.carro)
    
    def pedidoRandom(self, locais : list[str]):
        self.origem=random.choice(locais)
        locais.remove(self.origem)
        self.destino=random.choice(locais)
        self.numPassageiros=random.randint(1,4)
        minutos=random.randint(0,59)
        horas=random.randint(0,23)
        self.horario=str(horas)+":" + str(minutos)+"h"
        self.esperaMax=random.randint(180,900)#entre 3 a 15 minutos parece nice
        self.esperaAtual=0
        self.prioridade=random.choice(["normal", "urgente", "premium"])
        self.carro=random.choice(["Combustão", "Elétrico"])

        return self
    
    def incrementaEspera(self, segundos : int):
        self.esperaAtual += segundos

    def setHorario(self, horas : int, minutos : int):
        self.horario=str(horas)+":" + str(minutos)+"h"