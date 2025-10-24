"""
Module service - Gestion des services systemd
"""


def execute(connector, params):
    """
    Démarre, arrête ou redémarre un service systemd

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec 'name' (nom du service) et 'state' (started/stopped/restarted)
                'enabled' (bool, optionnel) pour activer au démarrage

    Returns:
        dict: Résultat de l'exécution
    """
    service_name = params.get("name")
    state = params.get("state", "started")
    enabled = params.get("enabled")

    if not service_name:
        return {"success": False, "message": "Aucun service spécifié", "error": ""}

    # Mapping des états vers les commandes systemctl
    state_commands = {
        "started": "start",
        "stopped": "stop",
        "restarted": "restart",
    }

    if state not in state_commands:
        return {
            "success": False,
            "message": f"État '{state}' non reconnu (utiliser 'started', 'stopped' ou 'restarted')",
            "error": "",
        }

    # Vérification de l'état actuel du service
    check_cmd = f"sudo systemctl is-active {service_name}"
    exit_code, stdout, stderr = connector.execute_command(check_cmd)
    is_active = stdout.strip() == "active"

    # Gestion de l'état du service
    action = state_commands[state]
    needs_action = True

    if state == "started" and is_active:
        needs_action = False
    elif state == "stopped" and not is_active:
        needs_action = False

    if needs_action or state == "restarted":
        service_cmd = f"sudo systemctl {action} {service_name}"
        exit_code, stdout, stderr = connector.execute_command(service_cmd)

        if exit_code != 0:
            return {
                "success": False,
                "message": f"Échec de l'action '{action}' sur le service '{service_name}'",
                "error": stderr,
            }

    # Gestion de l'activation au démarrage
    enable_msg = ""
    if enabled is not None:
        enable_action = "enable" if enabled else "disable"
        enable_cmd = f"sudo systemctl {enable_action} {service_name}"
        exit_code, stdout, stderr = connector.execute_command(enable_cmd)

        if exit_code == 0:
            enable_msg = f" et {'activé' if enabled else 'désactivé'} au démarrage"

    # Message de résultat
    state_msg = {
        "started": "démarré",
        "stopped": "arrêté",
        "restarted": "redémarré",
    }

    return {
        "success": True,
        "message": f"Service '{service_name}' {state_msg[state]}{enable_msg}",
    }
