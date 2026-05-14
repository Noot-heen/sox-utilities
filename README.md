# sox-cutter.py
Deux simples utilitaires pour faire des decoupages audio multiples sur le meme fichier

# Dependencies
BasE sur sox: `apt install sox`
Et Tkinter pour le GUI: `apt install python3-tk`

# Installation
- Installer les dependencies
- Deplacer les fichiers `sox-cutter.py` et `sox-player.py` dans un dossier `~/scripts/` ou la ou vous voulez (vous pouvez aussi ne pas les deplacer)
- Deplacez vous la ou vous avez mis ces deux fichiers, et faites un coup de `chmod +x sox-cutter` et `chmod +x sox-player`
- Creer le fichier `.bash_aliases` dans `/home/NOM_D_UTILISATEUR` s'il n'existe pas deja. Dedans vous ajoutez:
```
alias sox-cutter="/chemin/vers/le/fichier/sox-cutter.py"
alias sox-player="/chemin/vers/le/fichier/sox-player.py"
```
- et dans un terminal situE dans `/home/NOM_D_UTILISATEUR` vous faites `source .bash_aliases`

# Utilisation
- Naviguez au terminal a coup de `cd` vers le fichier MP3 a convertir
- `sox-player file.mp3` et vous utilisez le  GUI pour choisir oU mettre des cuts et ainsi generer le `cuts.txt`
- `sox-cutter file.mp3` qui va generer les cuts desirEs
- `sox-cutter --evaluate` ou `sox-cutter -e` dans un dossier avec `cuts.txt` pour savoir combien de secondes font chaque portion de cut sans enclancher les cuts

# Format des cuts
Creer un fichier nomme `cut.txt` et noter dans ce fichier les time stamps des *fins de portions* a cuter.
## Timestamp format supportes
- mm:ss -> la portion se termine ici et commence a la fin de la portion precedente (0:00 si il n'y en a pas)
- mm:ss-mm:ss -> pour avoir un debut de portion custom

# Limitation Connus
Le GUI est tres simple et ne permet pas de delete les cuts erronEs. Pour ca il faut aller dans `cuts.txt` et effacer soi meme, ou supprimer le fichier pour qu'il soit regEnErE de 0
