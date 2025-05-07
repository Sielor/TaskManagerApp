import socket
import threading
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import dh, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from model.classifier import Classifier
from database.databaseHandler import DatabaseHandler

class Server:
    def __init__(self,port):
        self.server=socket.socket()
        self.classifier = Classifier()
        self.databaseHandler = DatabaseHandler()
        self.server.bind(('0.0.0.0',port))
        self.server.listen(10)
        self.WaitingForConnections()

    def WaitingForConnections(self):
        while True:
            client,addr=self.server.accept()
            threading.Thread(target=self.ManageConnection,args=client).start()


    def ManageConnection(self,client):
        try:
            key=self.generate_key() #get Fernet symetric key
            #make secure RSA connection to send symetric key
            self.secure_connection(key,client)
            cipher_suite = Fernet(key)
            self.server_logic(client=client, cipher_suite=cipher_suite)
           
        except Exception as e: print(e)
           


    def server_logic(self,client,cipher_suite): #here you can write the server logic and protocol
        while True:
            data = client.recv(1024).decode()
            data = cipher_suite.decrypt(data).decode()
            #TODO: Implement the server logic with threads

        
    def generate_key(self):
        return Fernet.generate_key()
    
    def encrypt_key_with_rsa(self,key, public_key):
        encrypted_key = public_key.encrypt(
            key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return encrypted_key
    
    #the method gets public key from the client, encrypts symetric key with it and sends it
    def secure_connection(self,key,client):
        client_public_key_bytes=client.recv(1024)
        client_public_key = serialization.load_pem_public_key(
            client_public_key_bytes,
            backend=default_backend()
        )
        encrypted_key = self.encrypt_key_with_rsa(key, client_public_key)
        
        client.send(encrypted_key)