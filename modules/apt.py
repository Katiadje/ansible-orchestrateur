"""
Module apt - Gestion des paquets Debian/Ubuntu
"""


def execute(connector, params):
    """
    Installe ou supprime un paquet via apt

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec 'name' (nom du paquet) et 'state' (present/absent)

    Returns:
        dict: Résultat de l'exécution
    """
    package_name = params.get("name")
    state = params.get("state", "present")

    if not package_name:
        return {"success": False, "message": "Aucun paquet spécifié", "error": ""}

    # Vérification de l'état actuel du paquet
    check_cmd = f"dpkg -l | grep -w {package_name}"
    exit_code, stdout, stderr = connector.execute_command(check_cmd)

    is_installed = exit_code == 0

    # Installation
    if state == "present":
        if is_installed:
            return {
                "success": True,
                "message": f"Paquet '{package_name}' déjà installé",
                "changed": False,
            }

        # Installation avec apt
        install_cmd = (
            f"sudo DEBIAN_FRONTEND=noninteractive apt-get install -y {package_name}"
        )
        exit_code, stdout, stderr = connector.execute_command(install_cmd)

        if exit_code == 0:
            return {
                "success": True,
                "message": f"Paquet '{package_name}' installé",
                "changed": True,
            }
        else:
            return {
                "success": False,
                "message": f"Échec de l'installation de '{package_name}'",
                "error": stderr,
            }

    # Suppression
    elif state == "absent":
        if not is_installed:
            return {
                "success": True,
                "message": f"Paquet '{package_name}' déjà absent",
                "changed": False,
            }

        # Suppression avec apt
        remove_cmd = (
            f"sudo DEBIAN_FRONTEND=noninteractive apt-get remove -y {package_name}"
        )
        exit_code, stdout, stderr = connector.execute_command(remove_cmd)

        if exit_code == 0:
            return {
                "success": True,
                "message": f"Paquet '{package_name}' supprimé",
                "changed": True,
            }
        else:
            return {
                "success": False,
                "message": f"Échec de la suppression de '{package_name}'",
                "error": stderr,
            }

    else:
        return {
            "success": False,
            "message": f"État '{state}' non reconnu (utiliser 'present' ou 'absent')",
            "error": "",
        }
