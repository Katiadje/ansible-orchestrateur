"""
Module template - Rendu de templates Jinja2
"""

import os
import tempfile

from jinja2 import Environment, FileSystemLoader, Template


def execute(connector, params):
    """
    Applique un template Jinja2 et l'envoie sur le serveur distant

    Args:
        connector: Instance de SSHConnector
        params: Dictionnaire avec:
                - 'src': chemin du template local
                - 'dest': chemin de destination distant
                - 'vars': variables à injecter dans le template

    Returns:
        dict: Résultat de l'exécution
    """
    template_path = params.get("src")
    dest_path = params.get("dest")
    variables = params.get("vars", {})

    if not template_path or not dest_path:
        return {
            "success": False,
            "message": "Chemin du template et/ou destination manquants",
            "error": "",
        }

    try:
        # Lecture du template
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()

        # Rendu du template avec Jinja2
        template = Template(template_content)
        rendered_content = template.render(**variables)

        # Création d'un fichier temporaire avec le contenu rendu
        with tempfile.NamedTemporaryFile(
            mode="w", delete=False, encoding="utf-8"
        ) as tmp_file:
            tmp_file.write(rendered_content)
            tmp_file_path = tmp_file.name

        # Upload du fichier rendu
        success = connector.upload_file(tmp_file_path, dest_path)

        # Nettoyage du fichier temporaire
        os.unlink(tmp_file_path)

        if success:
            # Formatage des variables pour l'affichage
            vars_display = ", ".join([f"{k}={v}" for k, v in variables.items()])
            template_name = os.path.basename(template_path).replace(".j2", "")

            return {
                "success": True,
                "message": f"Template {template_name} appliqué avec les variables : {vars_display}",
            }
        else:
            return {
                "success": False,
                "message": f"Échec de l'upload du template vers {dest_path}",
                "error": "Vérifier les permissions et les chemins",
            }

    except FileNotFoundError:
        return {
            "success": False,
            "message": f"Template '{template_path}' introuvable",
            "error": "",
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Erreur lors du rendu du template",
            "error": str(e),
        }
