osd-working-color-space/
├── .gitignore
├── README.md              # Présentation rapide (Quoi et Pourquoi)
├── LICENSE
│
├── docs/                  # LA THÉORIE
│   ├── OSD_White_Paper.md # Le cœur du concept, les maths pures
│   └── diagrams/          # Graphiques explicatifs (chromaticity diagrams, curves)
│
├── implementations/       # LE PRODUIT FINI (Ce que les gens téléchargent)
│   ├── resolve/           # Vos fichiers .dctl propres
│   ├── luts/              # Si vous exportez des .cube
│   └── ocio/              # (Optionnel) Config OCIO pour plus tard
│
├── tools/                 # VOS SCRIPTS UTILITAIRES
│   ├── plotting/          # Scripts Python pour générer les courbes/graphes
│   └── validation/        # Scripts pour tester l'intégrité des maths
│
├── assets/                # RÉFÉRENCES VISUELLES
│   ├── test_charts/       # Images de chartes (Macbeth, etc.) traitées
│   └── samples/           # Images "Before/After" pour le README
│
└── sandbox/               # LE LABORATOIRE (Vos tests "crappy")
    ├── experimental_curve.py
    ├── trash_test.dctl
    └── random_ideas.txt