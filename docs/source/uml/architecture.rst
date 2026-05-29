Architecture UML
================

Diagramme de cas d'utilisation
------------------------------

.. image:: ../uml/assets/diagramme_cas_utilisation.png
   :alt: Diagramme de classes
   :align: center
   :width: 80%

- Playeur A
    Est obligé de configurer une partie pour jouer, une fois qu'elle a été configurée, il pourra jouer.
- Playeur B
    Est obligé d'attendre que le playeur A crée la partie pour pouvoir jouer.
- Playeur C
    Est obligé de rejoindre un lobby pour jouer une partie configurer par le Playeur A.
- AI
    Peut jouer uniquement si le playeur A joue en local et contre l'IA.

Classes
-------

.. image:: ../uml/assets/classes/classes.webp
   :alt: Class diagram
   :align: center
   :width: 90%

Liaison des classes
-------------------

.. image:: ../uml/assets/classes/liaison_classes.webp
   :alt: Class liaison diagram
   :align: center
   :width: 80%

Diagramme de séquence
---------------------

Diagramme d'états-transitions
-----------------------------

Diagramme d'activités
---------------------