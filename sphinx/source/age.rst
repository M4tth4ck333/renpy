Alter des Benutzers (User Age)
==============================

Um dir dabei zu helfen, Vorschriften einzuhalten, die eine Zugriffsbeschränkung
auf bestimmte Inhalte basierend auf dem Alter des Benutzers vorschreiben können,
stellt Ren'Py eine Plattformfunktionalität bereit, die dir eine Altersspanne
für den Benutzer liefert. Diese Information ist nur auf Plattformen verfügbar,
die sie unterstützen, und möglicherweise nur in bestimmten Rechtsräumen.

.. include:: inc/age


Beispiel
--------

::

    $ age_lower, age_upper = renpy.get_user_age()

    if age_upper < 18:
        # Der Benutzer ist sicher unter 18. Zugriff verweigern.
        jump under_18_screen
    elif age_lower >= 18:
        # Der Benutzer ist sicher über 18. Einlass gewähren.
        jump bypass_age_check
    else:
        # Den Benutzer nach seinem Alter fragen.
        jump age_check
