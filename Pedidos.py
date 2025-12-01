import random

class Pedido:

    def __init__(self):
       self.origem=""
       self.destino=""
       self.numPassageiros=0
       self.horario=""
       self.prioridade=""
       self.carro=""
  
    def __str__(self):
        return ("Origem: " + self.origem +
               "\nDestino: "+self.destino+
               "\nNúmero de Passageiros: "+ str(self.numPassageiros) +
               "\nHorario: "+self.horario +
               "\nPrioridade: "+self.prioridade+
               "\nCarro: "+self.carro)
    
    
    
    def pedidoRandom(self):
        locais= ["Sé de Braga", "Arco da Porta Nova", "Avenida da Liberdade", 
                 "Estação de Comboios", "Universidade do Minho", "Braga Parque",
                 "Bom Jesus", "Theatro Circo", "Parque da Ponte", "Forum Braga",
                "Campo das Hortas", "Praça da República", "Posto Galp Avenida", 
                 "Posto Repsol Variante", "Parque de Estacionamento Central", "Parque do Braga Parque"]

        self.origem=random.choice(locais)
        locais.remove(self.origem)
        self.destino=random.choice(locais)
        self.numPassageiros=random.randint(1,4)
        minutos=random.randint(0,59)
        horas=random.randint(0,23)
        self.horario=str(horas)+":" + str(minutos)+"h"
        self.prioridade=random.choice(["normal", "urgente", "premium"])
        self.carro=random.choice(["Combustão", "Elétrico"])
        return self

    def getOrigem(self):
        return self.origem
    
    def getDestino(self):
        return self.destino
    
    def getPrioridade(self):
        return self.prioridade