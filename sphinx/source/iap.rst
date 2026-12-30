=================
In-App-Käufe
=================

.. include:: third-party

Ren'Py enthält ein High-Level-Framework für In-App-Käufe. Derzeit
unterstützt es ausschließlich Freischalt-Käufe (Unlock-Style) über den
Apple App Store, Google Play und den Amazon Appstore.

Die Nutzung dieses Frameworks ist recht einfach und besteht aus den
folgenden Funktionen:

- Registriere in der Init-Phase des Spiels verfügbare Käufe über die
  Funktion :func:`iap.register`.
- Prüfe nach dem Spielstart mit :func:`iap.has_purchased`, ob ein Kauf
  bereits getätigt wurde.
- Ermögliche dem Nutzer den Kauf eines Artikels über die Funktion
  :func:`iap.purchase` oder die Aktion :func:`iap.Purchase`.
- Ermögliche dem Nutzer das Wiederherstellen von Käufen, die auf anderen
  Geräten getätigt wurden, über :func:`iap.restore` oder die Aktion
  :func:`iap.Restore`.

Um In-App-Käufe anbieten zu können, müssen die Käufe (einschließlich
eines zugehörigen Preises) in den jeweiligen Stores eingerichtet
werden.

IAP-Funktionen
--------------

.. include:: inc/iap

IAP-Aktionen
------------

.. include:: inc/iap_actions
