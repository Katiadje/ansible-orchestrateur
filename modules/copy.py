"""
Module copy - Copie de fichiers entre local et distant
"""


def execute(connector, params):
    """
    Copie un fichier du serveur distant vers le local, ou vice-versa

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec:
                - 'src': chemin source
                - 'dest': chemin destination
                - 'direction': 'upload' ou 'download' (par défaut: 'download')

    Returns:
        dict: Résultat de l'exécution
    """
    src = params.get("src")
    dest = params.get("dest")
    direction = params.get("direction", "download")

    if not src or not dest:
        return {
            "success": False,
            "message": "Chemins source et/ou destination manquants",
            "error": "",
        }

    if direction == "download":
        # Téléchargement depuis le serveur distant
        success = connector.download_file(src, dest)
        if success:
            return {
                "success": True,
                "message": f"Fichier {src} copié vers {dest}",
            }
        else:
            return {
                "success": False,
                "message": f"Échec du téléchargement de {src}",
                "error": "Vérifier les permissions et les chemins",
            }

    elif direction == "upload":
        # Upload vers le serveur distant
        success = connector.upload_file(src, dest)
        if success:
            return {
                "success": True,
                "message": f"Fichier {src} uploadé vers {dest}",
            }
        else:
            return {
                "success": False,
                "message": f"Échec de l'upload de {src}",
                "error": "Vérifier les permissions et les chemins",
            }

    else:
        return {
            "success": False,
            "message": f"Direction '{direction}' non reconnue (utiliser 'upload' ou 'download')",
            "error": "",
        }
