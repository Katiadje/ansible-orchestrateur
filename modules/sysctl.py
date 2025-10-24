"""
Module sysctl - Configuration des paramètres du noyau Linux
"""


def execute(connector, params):
    """
    Configure un paramètre sysctl

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec 'name' (paramètre) et 'value' (valeur)
                'permanent' (bool, optionnel) pour persister dans /etc/sysctl.conf

    Returns:
        dict: Résultat de l'exécution
    """
    param_name = params.get("name")
    param_value = params.get("value")
    permanent = params.get("permanent", False)

    if not param_name or param_value is None:
        return {
            "success": False,
            "message": "Paramètre ou valeur manquant(e)",
            "error": "",
        }

    # Application temporaire du paramètre
    set_cmd = f"sudo sysctl -w {param_name}={param_value}"
    exit_code, stdout, stderr = connector.execute_command(set_cmd)

    if exit_code != 0:
        return {
            "success": False,
            "message": f"Échec de la configuration de '{param_name}'",
            "error": stderr,
        }

    # Si permanent, ajout à /etc/sysctl.conf
    persistence_msg = ""
    if permanent:
        # Vérification si le paramètre existe déjà
        check_cmd = f"grep -q '^{param_name}' /etc/sysctl.conf"
        exit_code_check, _, _ = connector.execute_command(check_cmd)

        if exit_code_check == 0:
            # Mise à jour de la ligne existante
            update_cmd = (
                f"sudo sed -i 's/^{param_name}.*/{param_name} = {param_value}/' "
                f"/etc/sysctl.conf"
            )
            connector.execute_command(update_cmd)
        else:
            # Ajout de la nouvelle ligne
            add_cmd = f"echo '{param_name} = {param_value}' | sudo tee -a /etc/sysctl.conf > /dev/null"
            connector.execute_command(add_cmd)

        persistence_msg = " (permanent)"
    else:
        persistence_msg = " (non permanent)"

    return {
        "success": True,
        "message": f"Paramètre système '{param_name}' = {param_value}{persistence_msg}",
    }
