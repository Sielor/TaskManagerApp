import socket
import threading
import time
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import dh, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from datetime import datetime
import logging
logger = logging.getLogger(__name__)

class Client_server:

    def __init__(self,ip,port):
        self.client=socket.socket()
        self.ip = ip
        self.port = port
        logging.info(f"{datetime.now()} Server Initialized")

    def connect(self):
        logging.info(f"{datetime.now()} Server Attempting Connection")
        try:
            self.client.connect((self.ip, self.port))
            self.simetric_key=self.get_simetric_key() 
            self.cipher_suite = Fernet(self.simetric_key)
            logging.info(f"{datetime.now()} Server Connected!")
            return None
        except Exception as e:
            logging.error(f"{datetime.now()} Server Failed Connection with Error:\n{repr(e)}")
            return 1

    def send_data(self,data) -> list | None:
        logger.info("sending data:")
        logger.info(data)
        try:
            encoded_message = self.cipher_suite.encrypt(data.encode())
            self.client.send(encoded_message)
            logger.info("Data Sent!")
            response = self.client.recv(8192).decode()
            logger.info("Received Response!")
            response = self.cipher_suite.decrypt(response).decode()
            response = response.split('\n')
            logger.info("Response is:")
            logger.info(response)
            return response
        except Exception as e:
            logging.error(f"{datetime.now()} Server Failed Sending Message with Error:\n{repr(e)}")
            return None

    #generate public key, sends it to the server, and gets symetric fernet key
    def get_simetric_key(self):
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        public_key = private_key.public_key()
        #send public key to server - serialisation
        public_key_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        self.client.send(public_key_bytes)
        secures_key=self.client.recv(1024)
        simetric_key=self.decrypt_key_with_rsa(secures_key,private_key)
        return simetric_key

    def decrypt_key_with_rsa(self,encrypted_key, private_key):
        decrypted_key = private_key.decrypt(
            encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted_key
    