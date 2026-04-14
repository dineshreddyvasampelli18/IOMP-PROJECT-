import time
import tkinter
from tkinter import *
import math
import random
from threading import Thread 
import time 
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
import json
from web3 import Web3, HTTPProvider
import hashlib
import timeit

dct = defaultdict(list)
global canvas, text, details
details=''
transaction_time = []
global simulation_status

def readDetails(contract_type):
    global details
    details = ""
    blockchain_address = 'http://127.0.0.1:9545' #Blokchain connection IP
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'WSNSecurity.json' #WSN security contract code
    deployed_contract_address = '0xfd9f56268Df4c4D499BfC7133555F6dD39618bE2' #hash address to access wsn security contract
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi) #now calling contract to access data
    if contract_type == 'adduser':
        details = contract.functions.getUser().call()
    if contract_type == 'iotdata':
        details = contract.functions.getIOTData().call()    
    print(details)    

def saveDataBlockChain(currentData, contract_type):
    global details
    global contract
    details = ""
    blockchain_address = 'http://127.0.0.1:9545'
    web3 = Web3(HTTPProvider(blockchain_address))
    web3.eth.defaultAccount = web3.eth.accounts[0]
    compiled_contract_path = 'WSNSecurity.json' #WSN security contract file
    deployed_contract_address = '0xfd9f56268Df4c4D499BfC7133555F6dD39618bE2' #contract address
    with open(compiled_contract_path) as file:
        contract_json = json.load(file)  # load contract info as JSON
        contract_abi = contract_json['abi']  # fetch contract's abi - necessary to call its functions
    file.close()
    contract = web3.eth.contract(address=deployed_contract_address, abi=contract_abi)
    readDetails(contract_type)
    if contract_type == 'adduser':
        details+=currentData
        msg = contract.functions.addUser(details).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
    if contract_type == 'iotdata':
        details+=currentData
        msg = contract.functions.setIOTData(details).transact()
        tx_receipt = web3.eth.waitForTransactionReceipt(msg)
    	
def calculateDistance(iot_x,iot_y,x1,y1):
    flag = False
    for i in range(len(iot_x)):
        dist = math.sqrt((iot_x[i] - x1)**2 + (iot_y[i] - y1)**2)
        if dist < 60:
            flag = True
            break
    return flag     

def startIOTDataGenerate(iot_x,iot_y,canvas,text):
    class IOTThread(Thread):
        global transaction_time, simulation_status
        def __init__(self,iot_x,iot_y,canvas,text): 
            Thread.__init__(self) 
            self.iot_x = iot_x
            self.iot_y = iot_y
            self.canvas = canvas
            self.text = text
            #text.insert(END,'Request received from Client IP : '+ip+' with port no : '+str(port)+"\n") 
 
        def run(self):
            while(simulation_status):
                for i in range(len(iot_x)):
                    if simulation_status == True:
                        current_time = time.strftime("%Y/%m/%d-%H:%M:%S")
                        sense = random.randint(5, 45)
                        dct[i].append(str(sense)+","+str(current_time))
                        sense_data = str(i)+" "+str(sense)
                        h = hashlib.sha512(sense_data.encode())
                        hashcodes = h.hexdigest()
                        data = str(i)+"#"+str(sense)+"#"+str(current_time)+"#"+hashcodes+"\n"
                        start_time = timeit.timeit()
                        saveDataBlockChain(data,"iotdata")
                        end_time = timeit.timeit()
                        text.insert(END,"Plain Data : IOT "+str(i)+" sense temperature : "+str(sense)+" at time "+str(current_time)+"SHA512 = "+hashcodes+" Blockchain Transaction Time: "+str(end_time - start_time)+"\n")
                        transaction_time.append((end_time - start_time))
                        canvas.create_text(iot_x[i]+20,iot_y[i]-10,fill="red",font="Times 10 italic bold",text="IOT "+str(i))
                        time.sleep(1)
                        canvas.create_text(iot_x[i]+20,iot_y[i]-10,fill="darkblue",font="Times 10 italic bold",text="IOT "+str(i))                    
                    
    newthread = IOTThread(iot_x,iot_y,canvas,text) 
    newthread.start()
    
def startSimulation():
    global canvas, text
    global simulation_status
    iot = []
    iot_x = []
    iot_y = []
    simulation_status = True
    for i in range(0,20):
        run = True
        while run == True:
            x = random.randint(10, 450)
            y = random.randint(50, 600)
            flag = calculateDistance(iot_x,iot_y,x,y)
            if flag == False:
                iot_x.append(x)
                iot_y.append(y)
                run = False
                name = canvas.create_oval(x,y,x+40,y+40, fill="blue")
                canvas.create_text(x+20,y-10,fill="darkblue",font="Times 10 italic bold",text="IOT "+str(i))
                iot.append(name)
    startIOTDataGenerate(iot_x,iot_y,canvas,text)


def stopSimulation():
    global simulation_status
    simulation_status = False

def timeGraph():
    plt.figure(figsize=(10,6))
    plt.grid(True)
    plt.xlabel('Sense Number')
    plt.ylabel('Transaction Time')
    plt.plot(transaction_time)
    plt.legend(['Transaction Time'], loc='upper left')
    plt.title('Blockchain Transaction Time Graph')
    plt.show()

def Main():
    global canvas, text
    root = tkinter.Tk()
    root.geometry("1300x1200")
    root.title("Blockchain-based Federated Learning with SMPC Model Verification Against Poisoning Attack for Healthcare Systems")
    root.resizable(True,True)
    canvas = Canvas(root, width = 800, height = 700)
    canvas.pack()

    text=Text(root,height=30,width=60)
    scroll=Scrollbar(text)
    text.configure(yscrollcommand=scroll.set)
    text.place(x=750,y=160)
    font1 = ('times', 12, 'bold')
    
    graphButton = Button(root, text="Start WSN Simulation", command=startSimulation)
    graphButton.place(x=800,y=10)
    graphButton.config(font=font1)

    responseButton = Button(root, text="Transaction Processed Graph", command=timeGraph)
    responseButton.place(x=800,y=110)
    responseButton.config(font=font1)

    stopButton = Button(root, text="Stop simulation", command=stopSimulation)
    stopButton.place(x=800,y=60)
    stopButton.config(font=font1)

    root.mainloop()
   
 
if __name__== '__main__' :
    Main ()
    
