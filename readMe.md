## Bienvenue dans l'appli d'action tips sur Blender 

![image](image.png)

### ReadMe

Ce plug-in en python est une sorte de générateur de formes interactif pour Blender, qui sert d'outil ludique de révision de python.
Après chargement et exécution du script, on peut cliquer sur le bouton 'créer 182 cubes' de l'onglet 'LogoGrid' : les cubes tracent le logo de l'alliance rebelle dans Star Wars. C'est l'image png en 60x60 fournie. 

L'algorithme utilise le k-means (un algorithme qui sert à regrouper des données, ici : le contour noir sur blanc).

On peut cliquer sur chaque cube (le cube actif change de couleur) et puis cliquer sur le bouton 'Cliquer cube/texte', qui permet d'afficher un tips en python, dans une pop up et dans la console.

Il y a également un conteur d'XP simple qui compte le nombre de clics sur les boutons de l'appli.

Toutes les astuces en python sont dans une BDD, un fichier .json à la racine qui est lu par le programme.

Dans l'idée, le principe serait de cliquer chaque jour sur un nouveau cube afin de réviser en douceur.

