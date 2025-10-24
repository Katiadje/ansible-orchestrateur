"""
Module de gestion des connexions SSH
Utilise paramiko pour établir des connexions sécurisées
"""

import logging

import paramiko


class SSHConnector:
    """Gère les connexions SSH vers des serveurs distants"""

    def __init__(self, hostname, port, username, password=None, key_filename=None):
        """
        Initialise le connecteur SSH

        Args:
            hostname: Adresse IP ou nom d'hôte
            port: Port SSH (généralement 22)
            username: Nom d'utilisateur
            password: Mot de passe (optionnel)
            key_filename: Chemin vers la clé privée SSH (optionnel)
        """
        self.hostname = hostname
        self.port = port
        self.username = username
        self.password = password
        self.key_filename = key_filename
        self.client = None
        self.logger = logging.getLogger(__name__)

    def connect(self):
        """
        Établit la connexion SSH

        Returns:
            bool: True si la connexion réussit, False sinon
        """
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            connect_params = {
                "hostname": self.hostname,
                "port": self.port,
                "username": self.username,
            }

            if self.key_filename:
                connect_params["key_filename"] = self.key_filename
            elif self.password:
                connect_params["password"] = self.password
            else:
                self.logger.error(
                    "Aucune méthode d'authentification fournie (mot de passe ou clé)"
                )
                return False

            self.client.connect(**connect_params, timeout=10)
            self.logger.debug(f"Connexion SSH établie vers {self.hostname}:{self.port}")
            return True

        except paramiko.AuthenticationException:
            self.logger.error(f"Échec d'authentification sur {self.hostname}")
            return False
        except paramiko.SSHException as e:
            self.logger.error(f"Erreur SSH : {e}")
            return False
        except Exception as e:
            self.logger.error(f"Erreur de connexion : {e}")
            return False

    def execute_command(self, command):
        """
        Exécute une commande sur le serveur distant

        Args:
            command: Commande à exécuter

        Returns:
            tuple: (exit_code, stdout, stderr)
        """
        if not self.client:
            self.logger.error("Aucune connexion SSH active")
            return -1, "", "Aucune connexion SSH active"

        try:
            stdin, stdout, stderr = self.client.exec_command(command)
            exit_code = stdout.channel.recv_exit_status()
            stdout_text = stdout.read().decode("utf-8").strip()
            stderr_text = stderr.read().decode("utf-8").strip()

            return exit_code, stdout_text, stderr_text

        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution de la commande : {e}")
            return -1, "", str(e)

    def upload_file(self, local_path, remote_path):
        """
        Upload un fichier vers le serveur distant

        Args:
            local_path: Chemin local du fichier
            remote_path: Chemin distant de destination

        Returns:
            bool: True si réussi, False sinon
        """
        if not self.client:
            self.logger.error("Aucune connexion SSH active")
            return False

        try:
            sftp = self.client.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            return True
        except Exception as e:
            self.logger.error(f"Erreur lors de l'upload : {e}")
            return False

    def download_file(self, remote_path, local_path):
        """
        Télécharge un fichier depuis le serveur distant

        Args:
            remote_path: Chemin distant du fichier
            local_path: Chemin local de destination

        Returns:
            bool: True si réussi, False sinon
        """
        if not self.client:
            self.logger.error("Aucune connexion SSH active")
            return False

        try:
            sftp = self.client.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            return True
        except Exception as e:
            self.logger.error(f"Erreur lors du téléchargement : {e}")
            return False

    def disconnect(self):
        """Ferme la connexion SSH"""
        if self.client:
            self.client.close()
            self.logger.debug(f"Connexion SSH fermée vers {self.hostname}")
