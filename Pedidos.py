import random
import time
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
    
  

    def getOrigem(self):
        return self.origem
    
    def getDestino(self):
        return self.destino
    
    def getPrioridade(self):
        return self.prioridade

    def pedidoRandom(self, locais : list[str], segundos : int):
        while(True):
            self.origem, self.destino = random.sample(locais, 2)
            if not(
                (self.destino == "Parque do Braga Parque" and self.origem == "Braga Parque")
                or
                (self.origem == "Parque do Braga Parque" and self.destino == "Braga Parque")):
                break
                
            
        passageiros = [1,2,3,4,5,6,7]
        chance = [8,9,7,5,2,1,1] #chance de <= 4 = 84%
        self.numPassageiros=random.choices(passageiros, chance)[0]
        #minutos=random.randint(0,59)
        #horas=random.randint(0,23)
        self.horario=time.ctime(segundos)
        self.esperaMax=random.randint(180,900)#entre 3 a 15 minutos 
        self.esperaAtual=0
        self.prioridade=random.choices(["normal", "urgente", "premium"], [0.7,0.1,0.2])[0]#70%normal, 20%premium e 10%urgente
        self.carro=random.choices(["Combustão", "Elétrico"], [0.7, 0.3])[0]#70%combustão (indiferente) e 30%elétrico

        return self
    
    def incrementaEspera(self, segundos : int):
        self.esperaAtual += segundos

