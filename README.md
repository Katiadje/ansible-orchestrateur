# Orchestrateur Ansible Maison

Projet d'automatisation DevOps - M2 Dev Web

## Description

Outil pour automatiser des tâches sur des serveurs Linux via SSH. Inspiré d'Ansible mais en version simplifiée.

## Installation

Pré-requis : Python 3.8+

```bash
pip install -r requirements.txt
```

## Utilisation

```bash
python execute_tasks.py -f todos.yaml -i inventory.yaml
```

Options:
- `-f` : fichier des tâches
- `-i` : fichier inventaire des serveurs

## Modules disponibles

### command
Exécute des commandes shell
```yaml
- module: command
  params:
    cmd: echo "hello"
```

### apt
Gère les paquets debian
```yaml
- module: apt
  params:
    name: nginx
    state: present
```

### service
Démarre/arrête des services
```yaml
- module: service
  params:
    name: nginx
    state: started
    enabled: true
```

### sysctl
Configure le kernel Linux
```yaml
- module: sysctl
  params:
    name: net.core.somaxconn
    value: 8192
```

### copy
Transfert de fichiers
```yaml
- module: copy
  params:
    src: ./file.txt
    dest: /remote/path/file.txt
    direction: upload
```

### template
Templates Jinja2
```yaml
- module: template
  params:
    src: templates/config.j2
    dest: /etc/app/config
    vars:
      port: 8000
```

## Architecture

```
ansible-maison/
├── execute_tasks.py       # script principal
├── ssh_connector.py       # connexion SSH
├── task_executor.py       # exécution des tâches
├── modules/               # modules
│   ├── apt.py
│   ├── command.py
│   ├── copy.py
│   ├── service.py
│   ├── sysctl.py
│   └── template.py
├── templates/
├── todos.yaml
├── inventory.yaml
└── requirements.txt
```

## Fichiers de config

### inventory.yaml
```yaml
hosts:
  webserver:
    host: 192.168.1.10
    port: 22
    username: admin
    password: motdepasse
```

### todos.yaml
```yaml
tasks:
  - module: apt
    params:
      name: nginx
      state: present
```

## Technologies utilisées

- Python 3
- Paramiko (SSH)
- Click (CLI)
- PyYAML
- Jinja2

## Fonctionnement

1. Le script charge les fichiers YAML
2. Se connecte en SSH aux serveurs
3. Exécute les modules un par un
4. Affiche les résultats

## Problèmes rencontrés

- Gestion des permissions sudo via SFTP (pas possible directement)
- Configuration de VirtualBox pour la redirection de ports
- Encodage UTF-8 dans les logs

## Améliorations possibles

- Parallélisation des tâches
- Meilleure gestion des erreurs
- Ajout de plus de modules
- Mode dry-run
- Interface web

## Tests

Pour tester sur une VM Ubuntu:

1. Configurer VirtualBox avec redirection port 2222 → 22
2. Installer openssh-server dans la VM
3. Modifier inventory.yaml avec les bons credentials
4. Lancer le script

## Notes

Projet réalisé dans le cadre du cours Docker/Infrastructure.
Objectif: comprendre les principes d'automatisation et d'orchestration.

---

Katia Djellali - M2 Dev Web - 2025