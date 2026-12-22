#!/usr/bin/env bash
# Pose l'entrée de menu du centre et ses commandes dans ~/.local/bin. Relançable. Ne remplace jamais un
# fichier qui n'est pas de lui ; ne touche ni à tmux ni à kitty.
#   install.sh             le poste, avec bureau
#   install.sh --serveur   le serveur : la seule commande presse-papiers
set -euo pipefail
ici=$(dirname "$(readlink -f "$0")")
conf="${XDG_CONFIG_HOME:-$HOME/.config}/yah-control-center/config.toml"

lier() {
  if [ -e "$1" ] && [ ! -L "$1" ]; then echo "$1 existe et n'est pas un lien : laissé tel quel" >&2; exit 1; fi
  mkdir -p "$(dirname "$1")"; ln -sfn "$2" "$1"; echo "  → $1"
}

lier "$HOME/.local/bin/presse-papiers" "$ici/bin/presse-papiers"
[ "${1:-}" != --serveur ] || exit 0
for c in kitty ssh wl-paste notify-send python3; do
  command -v "$c" >/dev/null || { echo "il manque : $c" >&2; exit 1; }
done
lier "$HOME/.local/bin/vps-centre" "$ici/bin/vps-centre"
menu="${XDG_DATA_HOME:-$HOME/.local/share}/applications/vps-centre.desktop"
mkdir -p "$(dirname "$menu")"
# Un lien (ancienne installation) est remplacé, pas suivi : écrire à travers changerait sa cible.
[ ! -L "$menu" ] || rm "$menu"
sed "s|@DOSSIER@|$ici|" "$ici/applications/vps-centre.desktop" >"$menu"; echo "  → $menu"
if [ ! -e "$conf" ]; then
  mkdir -p "$(dirname "$conf")"; cp "$ici/config.exemple.toml" "$conf"
  echo "  → $conf : modèle copié, à régler avant d'ouvrir le centre"
fi
