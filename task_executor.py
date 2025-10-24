"""
Module d'exécution des tâches
Coordonne l'exécution des différents modules
"""

import logging
from importlib import import_module


class TaskExecutor:
    """Exécute les tâches définies dans le fichier YAML"""

    def __init__(self, connector, host_name):
        """
        Initialise l'exécuteur de tâches

        Args:
            connector: Instance de SSHConnector
            host_name: Nom de l'hôte pour l'affichage
        """
        self.connector = connector
        self.host_name = host_name
        self.logger = logging.getLogger(__name__)

    def execute_tasks(self, tasks):
        """
        Exécute une liste de tâches

        Args:
            tasks: Liste des tâches à exécuter

        Returns:
            dict: Statistiques d'exécution
        """
        success_count = 0
        total_count = len(tasks)

        for task in tasks:
            module_name = task.get("module")
            params = task.get("params", {})

            if not module_name:
                self.logger.warning("Tâche sans module spécifié, ignorée")
                continue

            success = self._execute_single_task(module_name, params)
            if success:
                success_count += 1

        return {"success": success_count, "total": total_count}

    def _execute_single_task(self, module_name, params):
        """
        Exécute une tâche unique

        Args:
            module_name: Nom du module à utiliser
            params: Paramètres du module

        Returns:
            bool: True si la tâche réussit, False sinon
        """
        try:
            # Import dynamique du module
            module = import_module(f"modules.{module_name}")

            # Récupération de la fonction execute du module
            if not hasattr(module, "execute"):
                self.logger.error(
                    f"Le module '{module_name}' n'a pas de fonction execute()"
                )
                return False

            # Exécution du module
            result = module.execute(self.connector, params)

            # Affichage du résultat
            if result.get("success"):
                print(f"[{self.host_name}] ✅ {result.get('message', 'Tâche réussie')}")
                return True
            else:
                print(f"[{self.host_name}] ❌ {result.get('message', 'Tâche échouée')}")
                if result.get("error"):
                    self.logger.error(f"Erreur : {result['error']}")
                return False

        except ModuleNotFoundError:
            self.logger.error(f"Module '{module_name}' introuvable")
            print(f"[{self.host_name}] ❌ Module '{module_name}' non disponible")
            return False
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution du module : {e}")
            print(f"[{self.host_name}] ❌ Erreur inattendue : {e}")
            return False
