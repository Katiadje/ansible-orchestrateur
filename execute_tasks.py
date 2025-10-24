#!/usr/bin/env python3
"""
Orchestrateur d'instructions distantes (Ansible maison)
Script principal pour exécuter des tâches sur des serveurs distants
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

import click
import yaml

from ssh_connector import SSHConnector
from task_executor import TaskExecutor


def setup_logging():
    """Configure le système de logging"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def load_yaml_file(filepath):
    """Charge un fichier YAML"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logging.error(f"Fichier introuvable : {filepath}")
        sys.exit(1)
    except yaml.YAMLError as e:
        logging.error(f"Erreur de parsing YAML dans {filepath} : {e}")
        sys.exit(1)


@click.command()
@click.option(
    "-f",
    "--file",
    "tasks_file",
    required=True,
    type=click.Path(exists=True),
    help="Chemin vers le fichier YAML des tâches",
)
@click.option(
    "-i",
    "--inventory",
    "inventory_file",
    required=True,
    type=click.Path(exists=True),
    help="Chemin vers le fichier YAML de l'inventaire",
)
def main(tasks_file, inventory_file):
    """
    Orchestrateur d'instructions distantes

    Exécute des tâches définies dans un fichier YAML sur des serveurs
    distants listés dans un inventaire.
    """
    setup_logging()
    logger = logging.getLogger("main")

    logger.info("🚀 Démarrage de l'orchestrateur")

    # Chargement des fichiers
    tasks = load_yaml_file(tasks_file)
    inventory = load_yaml_file(inventory_file)

    if not tasks or "tasks" not in tasks:
        logger.error("Le fichier de tâches ne contient pas de section 'tasks'")
        sys.exit(1)

    if not inventory or "hosts" not in inventory:
        logger.error("Le fichier d'inventaire ne contient pas de section 'hosts'")
        sys.exit(1)

    # Statistiques globales
    global_stats = {}

    # Traitement pour chaque hôte
    for host_name, host_config in inventory["hosts"].items():
        logger.info(
            f"Connexion à {host_name} ({host_config['host']}:{host_config.get('port', 22)})"
        )

        # Établissement de la connexion SSH
        connector = SSHConnector(
            hostname=host_config["host"],
            port=host_config.get("port", 22),
            username=host_config["username"],
            password=host_config.get("password"),
            key_filename=host_config.get("key_file"),
        )

        if not connector.connect():
            logger.error(f"❌ Impossible de se connecter à {host_name}")
            global_stats[host_name] = {"success": 0, "total": len(tasks["tasks"])}
            continue

        # Exécution des tâches
        executor = TaskExecutor(connector, host_name)
        stats = executor.execute_tasks(tasks["tasks"])

        # Fermeture de la connexion
        connector.disconnect()

        logger.info(f"Fin de traitement pour {host_name}\n")
        global_stats[host_name] = stats

    # Affichage du résumé
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ")
    print("=" * 60)
    for host_name, stats in global_stats.items():
        status_icon = "✔️" if stats["success"] == stats["total"] else "⚠️"
        print(
            f"{status_icon} {host_name} : {stats['success']} tâches réussies / {stats['total']}"
        )
    print("=" * 60)


if __name__ == "__main__":
    main()
