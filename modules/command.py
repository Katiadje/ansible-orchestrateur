"""
Module command - Exécution de commandes shell
"""


def execute(connector, params):
    """
    Exécute une commande shell sur le serveur distant

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec 'cmd' (commande à exécuter)

    Returns:
        dict: Résultat de l'exécution
    """
    command = params.get("cmd")
    if not command:
        return {"success": False, "message": "Aucune commande spécifiée", "error": ""}

    exit_code, stdout, stderr = connector.execute_command(command)

    if exit_code == 0:
        return {
            "success": True,
            "message": f"Commande personnalisée exécutée : {command}",
            "stdout": stdout,
        }
    else:
        return {
            "success": False,
            "message": f"Échec de la commande : {command}",
            "error": stderr or stdout,
        }
