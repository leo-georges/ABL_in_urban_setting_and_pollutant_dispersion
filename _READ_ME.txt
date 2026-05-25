Projet PHYCITE Simulation d'écoulement atmosphérique et dispersion de polluant avec STAR6CCM+
Disclamer : les résultats exposés ne sont pas à jour à cause d'une erreur dans la condition limite pour TKE.
La simulation la plus récente corrige cette erreur : les résultats à jour sont stockésdans le repository /plots


Leo GEORGES (leo.georges@eleves.ec-nantes.fr)
Ariel MONTEIRO (ariel.monteiro@eleves.ec-nantes.fr)

Livrables:
---- Produits ----
- Sim : sim_cedval_B1-1_final_rerun.sim : fichier simulation STAR-CCM+
- solidWorks : 
	- Domain_xyz.x_t : domaine vide
	- CEDVAL_B1_3x7.x_t : réseau d'obstacle
- B1-1-GEOM.xlsx : géometrie du problème (domaine vide et réseau d'obstacles en adimensionné (H) et absolu (m)). 

---- Données expérimentales et Chen (2013) ----
- B1-1-TR.xlsx : résultats expérimentaux obtenus en soufflerie EWTL Université d'Hambourg
- B1-1-AF.xlsx : profil de vent et TKE expérimental incident 
- Chen_Liu_2013.xlsx : résultats de la simultion de Chen et Liu (2013) 
	- WP : profils de vent en X=0.56;Y=0, X=0.8;Y=0, X=1.04;Y=0, X=0.56;Y=-1, X=0.8;Y=-1, X=1.04;Y=-1.
	- TKE_sim : profil de TKE en X=0.56;Y=0, X=0.8;Y=0, X=1.04;Y=0, X=0.56;Y=-1, X=0.8;Y=-1, X=1.04;Y=-1.
	- K_sim : Concentration adimensionnée de polluant dans l'axe tranversal à Z=0.06 en X=0.52, X=0.60, X=0.76, X=0.92, X=1.08, X=1.16.


---- Resultats de simulation STAR-CCM+ ----
/!\ les noms des headers que j'ai choisi corrompent les fichier .csv si ouverts avec lecteur csv ou excel. Lisible dans Python avec Pandas DataFrame.
Autre solution possible: renommer les sondes dans le fichier simulation puis re-extraire les fichiers?

- B1-1_starccm_........csv :
	- af : profil de vent incident
	- af_tke : profil de tke incident
	- K : concentration à Z=0.06 en X=0.52, X=0.60, X=0.76, X=0.92, X=1.08, X=1.16, X=1.20, X=1.28, X=1.36, X=1.44. Pas encore adimensionnalisé !!!
	- wp, tke_profile : wind profile et tke en X=0.56;Y=0, X=0.8;Y=0, X=1.04;Y=0, X=0.56;Y=-1, X=0.8;Y=-1, X=1.04;Y=-1.
	- plane : champ de vitesse ou concentration dans le plan specifié

---- Post-traitement ----
- pp_cedval_B1-1.py : script python pour le post-traitement. Permet de générer les graphes dans le dossier 'plots'. Le script est rédigé pour les fichiers et variables nommées telles quelles.
- plots : plots mis à jours


