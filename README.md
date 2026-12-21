# Paint 
Programme de dessin en Python sur Numworks
> Remarque: <br>
>Epsilon et Omega (sauf `draw_line`) ne prennant pas en charge les fonctions `draw_line`, `fill_circle` et `fill_polygon` de Kandinsky, le module `menu.py` ainsi que l'application de dessin, ne sont compatibles qu'avec Upsilon (jusqu'à adaptation).

## Application de dessin avancée
Pour utiliser l'application de dessin, merci de téléverser aussi `menu.py` sur votre NumWorks.

### Commandes
- Flèches directionnelles pour bouger le curseur 
- OK pour dessiner/action
- BACKSPACE pour effacer 
- BACK/HOME pour quitter
- TOOLBOX pour accéder au menu de configuration (utiliser les flèches directionnelles et OK/Right pour confirmer)
- 4/6 pour changer de mode

### Modes
- Draw: Dessin par défaut (OK pour dessiner)
- Erase: Effaser un point en utilisant OK
- Line: Si vous appuyez sur OK, cela créera un premier point de commencement; appuyez une deuxième fois sur OK sur une autre position et cela vous créera une ligne
- Fill: Si vous appuyez sur OK, cela remplira soit toute la zone de dessin, soit une zone définie par des contours de la même couleur
- Pick: Récupérer une couleur en utilisant OK 

## Module `menu.py`

Hors du programme de dessin, vous pouvez bien évidemment utiliser le module `menu.py`. <br>
Voici donc une documentation du module:

### `draw_menu()`

Arguments:
- title (str): Titre du menu
- options (list): Options du menu
- index_selected (int): Option où commencer
- left_arrow (bool): Si oui, alors appuyer sur `KEY_LEFT` renverra `-1`

Retour : <br>
- res: Soit `null`, soit `-1` (si `KEY_LEFT` est appuyé et que `left_arrow` est activé), soit `index_selected` (l'option sur laquelle vous avez cliquer)
- values: Renvoie les valeurs des options de type `color_picker` et `cursor` (par défaut `[]`)
- selected_value: Si une option de type `text` contient un champ `value` il retournera ce qu'il contient si l'option est sélectionnée (par défaut `0`)

Le `return` est sous forme de liste:
```json
menu = [
    res,
    values,
    selected_value
]
```
Pour récupérer `res` il faudra donc faire `menu[0]`, `values`: `menu[1]` et `selected_value`: `menu[2]`

#### Argument `options`:

L'argument `options` est une liste qui contient un ou plusieurs dictionnaire; ceux là contiennent tous obligatoirement les champs `type` (str) et `text` (str). <br>
Voici la liste de type disponible:
- `classic`: Affiche un texte et renvoie simplement son index (position de l'option dans la liste) ou, si `value` est présent il renvoie sa valeur
- `cursor`: Affiche un curseur pour sélectionner une valeur entre `min_value` et `max_value` en utilisant `KEY_LEFT`/`KEY_RIGHT` pour enlever/ajouter `step` à `value`
- `color_picker`: Affiche la couleur correspondant à `value` et si l'on clique sur l'option, un menu de sélection de couleur apparaîtra

#### Exemples d'utilisation:

##### Exemple 1: Option
```python
draw_menu("Menu",
"options":[
    {
        "type":"classic",
        "text":"Option"
    }
]
)
```
![Exemple 1 - Option](screen/ex1_opt.png)

##### Exemple 2: Curseur
```python
draw_menu("Menu", [
{
    "type":"cursor",
    "value_id":2,
    "text":"Curseur",
    "value":10,
    "min_value":2,
    "max_value":20,
    "step":2
}
])
```
![Exemple 2 - Cursor](screen/ex2_cursor.gif)

##### Exemple 3: Color picker
```python
draw_menu("Menu", [
{
    "type":"color_picker",
    "value_id":1,
    "text":"Color",
    "value":(200,200,200)
}])
```
![Exemple 3 - Color Picker](screen/ex3_colorpicker.gif)

##### Exemlpe 4: Tout 
```python
draw_menu("Menu", [
{
    "type":"classic",
    "text":"Option"
},
{
    "type":"color_picker",
    "value_id":1,
    "text":"Color",
    "value":(200,200,200)
},
{
    "type":"cursor",
    "value_id":2,
    "text":"Curseur",
    "value":10,
    "min_value":2,
    "max_value":20,
    "step":2
}
])
```
![Exemple 4 - All](screen/ex4_all.gif)

### `draw_info()`

Arguments:
- title (str): Titre de l'info box
- message (str): Message de l'info box
- choices (bool): Si oui, alors un choix "Yes"/"No" sera proposé
- yes_choice (str): Remplacer le texte du choix "Yes"
- no_choice (str): Remplacer le texte du choix "No"

Condition d'utilisation: 
- Le message doit faire moins de 55 caractères

Retour:
- `None` ou `index_selected` (bool)

#### Exemples d'utilisation:

##### Sans choix "Yes/No":

```python
draw_info("Info","Hello, World!")
```

![Info Box sans choix](screen/infobox_1.png)

#### Avec choix "Yes/No":

```python
draw_info("Info","Hello, World!",choices=True)
```

![Info Box avec choix](screen/infobox_2.png)