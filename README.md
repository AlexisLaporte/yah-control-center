# yah-control-center

Une fenêtre [kitty](https://sw.kovidgoyal.net/kitty/) pour suivre et piloter des sessions Claude Code sur
plusieurs machines : la liste des sessions à gauche, la session choisie à droite. L'état des sessions vient
de [yah](https://github.com/AlexisLaporte/yah-server) ; les sessions du serveur tournent dans tmux et continuent
quand la fenêtre se ferme.

Il faut :

- un serveur yah, et [yah-client](https://github.com/AlexisLaporte/yah-client) installé sur les deux machines. Le centre
  lit son fichier `~/.config/yah/client.json` : en mode 600, avec `url`, `token` et `machine` ; `accessId` et
  `accessSecret` seulement si yah est derrière Cloudflare Access ;
- sur le poste : Linux avec Wayland, kitty, `wl-clipboard`, `notify-send`, Python 3.11 ou plus récent ;
- sur le serveur : tmux, Claude Code et un accès ssh par clé, sans mot de passe à taper.

## Installer

Sur le poste :

```sh
git clone https://github.com/AlexisLaporte/yah-control-center.git
cd yah-control-center
./install.sh
```

1. Règle `~/.config/yah-control-center/config.toml`, copié du modèle `config.exemple.toml` : le nom du serveur dans yah,
   son nom pour ssh, et le chemin de `bin/sessions` de yah-client, le même sur les deux machines.
2. Vérifie que `ssh <serveur> true` passe sans rien demander.
3. Ouvre « Sessions » dans le menu des applications, ou lance `vps-centre`.

Sur le serveur : reprends `tmux/tmux.conf` dans `~/.tmux.conf`, pour que Maj+Entrée arrive à Claude Code. Pour la
commande `presse-papiers` (plus bas), clone aussi le dépôt et lance `./install.sh --serveur`.

L'installation ne pose que des liens dans `~/.local/bin`, une entrée de menu et ce fichier de réglages : les effacer la
défait. Garde le dossier cloné en place, le centre tourne depuis lui. `git pull` le met à jour ; les fenêtres
ouvertes reprennent la nouvelle liste d'elles-mêmes.

## Lire la liste

- chaque session reste à sa place, dans son projet : point orange, elle attend ta réponse (une question à l'écran, ou une
  demande de son rôle, dont le sujet est écrit dessous) ou n'est pas lue (un tour fini que tu n'as pas encore vu) ; point bleu, au travail, avec sa tâche
  en cours ; point gris, au repos, sur une seule ligne. Ctrl+Tab va à la prochaine qui t'attend, F3 ne montre qu'elles ;
- sur un projet replié, le point orange dit combien de ses sessions t'attendent ;
- sous les filtres, l'état du direct (yah-live) de chaque machine : « en direct », ou « coupé » avec la raison (arrêté, pas
  relié à yah, rien d'autorisé) ;
- sous un sous-manager, son équipe, par son nom, ses rôles en retrait. Au-delà de 6 rôles elle est repliée au départ ; Entrée,
  Espace ou un clic la replie ou la déplie, et ton choix est gardé sur ce poste, pour toutes les fenêtres. Repliée, elle dit
  combien de ses rôles sont au travail et combien t'attendent (le sous-manager compris), et montre encore ceux qui
  t'attendent, ne sont pas lus ou ont une tâche à faire d'abord ; ailleurs, ses rôles disent « sous … » ;
- à droite, depuis quand la session est dans cet état ;
- en rouge sous une session : sa tâche la plus pressante (★ : ta priorité), et `+N` pour les autres ; au repos, ou sur un
  projet replié, `N à faire`. yah les choisit, le centre n'a pas de règle à lui ;
- `▸` la session affichée, `▹` une session ouverte dans cette fenêtre, hors de vue ; `↺` une session à reprendre.

Une fenêtre suit tous les projets, ou seulement ceux que tu choisis ; la ligne sous le titre le dit. Clic droit sur un
projet : « Ne suivre que lui », « Suivre aussi », « Ne plus suivre », « Suivre tous les projets ». Un projet suivi est
en haut, avec ses alertes, et en gras tant qu'une de ses sessions t'attend ; les autres sont masqués derrière
« + n autres projets », qu'un clic montre, repliés, grisés, sans alerte. Les projets suivis sont dans l'ordre où tu les as
choisis ; Ctrl+Maj+↑ et Ctrl+Maj+↓ sur un projet le déplacent, dans cette fenêtre seulement. Un clic simple sur un projet le plie ou le déplie, sans changer ce que la fenêtre suit.

« Couleur du nom ▸ », au même menu, colore le nom du projet : rouge, orange, olive, vert, turquoise, bleu,
violet, rose ou sable. Le choix est gardé dans yah : toutes les fenêtres le suivent.

« Clore le projet », au même menu, coupe toutes ses sessions ouvertes après confirmation. Chacune garde sa conversation,
à reprendre d'un clic ; celles qui travaillent ou posent une question restent ouvertes, et la liste les nomme.

Au lancement, le centre propose les fenêtres fermées, la dernière d'abord : une seule, ou « Les rouvrir toutes » (celles
fermées dans les 3 jours avant la dernière). Chacune retrouve ses projets et la session du serveur qu'elle affichait, si elle
tourne encore. Échap ouvre une fenêtre neuve ; clic droit, « Reprendre une fenêtre fermée… », y revient.

| Touche | Effet |
|---|---|
| Ctrl+Tab, Ctrl+Maj+Tab | session qui t'attend, suivante ou précédente, dans les projets suivis : d'abord celles qui attendent ta réponse, puis les non lues |
| Maj+↑, Maj+↓ | session précédente ou suivante |
| Ctrl+Maj+F | trouver une session par son nom |
| Ctrl+Maj+T | nouvelle session dans le projet |
| Ctrl+Maj+X | fermer la vue ; la session continue |
| Ctrl+Maj+Q | couper la session affichée, à reprendre plus tard ; elle refuse si elle travaille ou te pose une question |
| Ctrl+Maj+M | masquer la session affichée et passer à la suivante, ou la démasquer. Masquée, elle est grisée et hors des roulements ; un rôle fermé se masque par son menu : grisé, au bout des fermés, il n'en sort plus pour une tâche à faire ; si elle t'attend, sa ligne le dit (« t'attend », « non lu ») et elle reste comptée et montrée |
| Ctrl+Maj+↑, Ctrl+Maj+↓ | monter ou descendre le rôle dans son projet, ou le projet choisi dans la fenêtre |
| Ctrl+Maj+Z | plier les projets suivis ; s'ils le sont tous, les déplier |
| Ctrl+Maj+A | la même chose, pour tous les projets |
| F3, ou un clic en haut de la liste | le filtre : ouvertes, t'attendent, au travail, fermées |
| F2 | le menu : tout ce qui se fait ici, dont ce qui n'a pas de raccourci |
| clic droit dans la liste | le menu de la ligne |
| Ctrl+V | coller, images comprises |
| F1 | tous les raccourcis |

Tout marche depuis la session. Les raccourcis sont dans `kitty/kitty.conf` ; une fenêtre déjà ouverte les relit avec
Ctrl+Maj+F5.

## Le presse-papiers

Ctrl+V avec une image, dans une session du serveur : l'image part par ssh dans `~/.cache/presse-papiers/` du serveur,
lisible de ton seul compte. Celles de plus de 7 jours sont effacées au collage suivant.

L'inverse, le serveur qui lit le presse-papiers du poste, est désactivé par défaut. Avec
`lu_par_le_serveur = true` sous `[presse_papiers]`, et tant qu'une fenêtre du centre est ouverte, **tout programme
du compte, sur le serveur, peut lire le texte du presse-papiers du poste** avec `presse-papiers`. Une notification
le signale avant chaque lecture ; aucune confirmation n'est demandée. Un secret marqué comme tel par un gestionnaire de mots de passe n'est pas transmis.

Le serveur peut aussi remplacer ce texte : `commande | presse-papiers --copier`, désactivé par défaut
(`ecrit_par_le_serveur = true`), avec une notification à chaque fois. Relis ce que tu colles dans un terminal : le
texte ne vient pas de toi.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `bin/vps-centre` | ouvre la fenêtre ; branche une session tmux du serveur |
| `bin/vps-centre-liste` | la liste et tous ses gestes |
| `bin/vps-veilleur` | reçoit les demandes du serveur (session à montrer, presse-papiers) |
| `bin/vps-raccourcis` | la fenêtre des raccourcis |
| `bin/vps-coller` | Ctrl+V : envoie une image au serveur |
| `bin/presse-papiers` | sur le serveur, lit ou remplace (`--copier`) le presse-papiers du poste |
| `bin/reglages.py` | lit et vérifie les réglages |

Le centre lit yah par ses routes (`/team`, `/projects`, `/actors`). Il partage deux choses avec le
mod yah : le fichier `~/.local/state/kitty-vps/a-ouvrir` du serveur, où le mod écrit les sessions à montrer, et
la variable `YAH_RENDU`, qui lui dit sur quel poste une session est affichée.
