# OSD Working Color Space

**OSD Working Color Space**, also known as **OSDwcs**, is a scene-referred working color space designed to facilitate the use of **legacy color grading tools** within a modern color-managed workflow.

It is not intended to replace DaVinci Wide Gamut, ACES or other existing industry standards.
It is a personal working color space, and passion project, designed around a specific grading philosophy and workflow.

**OSDwcs** consists of two primary components:
1. **OSD Log8P413**: A logarithmic transfer function where **eight printer-light points** correspond precisely to **one stop** of exposure.
2. **OSD Wide Gamut**: A working color gamut optimized to encompass industry-standard production gamuts without introducing excessive volume.




Pour Béatrice - à finir  : 

La raison que je n'utilise pas DaVinci Wide Gamut Intermediate :
* Réponse non "linéaire" de l'exposision avec le offset.
* Middle Gray point too low personnaly - .336 instead of .413, closer to Cineon middle gray arround .435

La raison que je n'utilise pas ACEScct :
* Réponse linéaire de l'exposition ("pure log"), mais réponse très forte du toe.
* Gamut AP1 utilise le ACESwhite, nécessitant un CAT qui est une étape de trop dans 90% des projets que je colorise.
* Gamut AP1 trop restrain (gamut clipping), et angle de du gamut shift les couleurs en log (skintone trop "jaune") 

La raison que je n'utilise pas ACEScc :
* Aucun toe pour smoother les noirs lors d'ajustemente extrême.
___

## Credits & License
**OSD Working Color Space (OSDwcs)**  
Developed by Olivier Séguin-Dang  
Source: `https://codeberg.org/OSDanger/osd-working-color-space`  

[![CC BY-SA 4.0][cc-by-sa-shield]][cc-by-sa]

This work is licensed under a
[Creative Commons Attribution-ShareAlike 4.0 International License][cc-by-sa].

[![CC BY-SA 4.0][cc-by-sa-image]][cc-by-sa]

[cc-by-sa]: http://creativecommons.org/licenses/by-sa/4.0/
[cc-by-sa-image]: https://licensebuttons.net/l/by-sa/4.0/88x31.png
[cc-by-sa-shield]: https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg
