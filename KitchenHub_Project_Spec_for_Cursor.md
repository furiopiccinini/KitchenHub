# KitchenHub --- Project Brief & Technical Specification

> Documento di progetto per Cursor.\
> Versione: 0.1 --- dicembre 2026\
> Stato: architettura proposta, da validare dopo l'ispezione
> dell'hardware.

## 1. Visione

KitchenHub è un hub domestico per cucina e musica, realizzato
recuperando un vecchio tablet Amazon Kindle Fire come terminale touch e
utilizzando un iMac Intel (indicativamente 2013--2016) come host sempre
acceso.

Il tablet **non è il server**: è un client UI che apre una Progressive
Web App (PWA) via browser in modalità kiosk. Backend, database, logica
applicativa e integrazioni risiedono sull'iMac.

Obiettivi principali:

-   Ricettario personale centralizzato, con importazione da URL e
    inserimento manuale.
-   Modalità cucina ottimizzata per touchscreen, con istruzioni
    passo-passo e timer.
-   Lista della spesa condivisa e aggiornata da più dispositivi.
-   Controller musicale per servizi compatibili e musica locale.
-   Integrazione vocale con Alexa, se tecnicamente e commercialmente
    praticabile.
-   Funzioni AI opzionali per suggerimenti di ricette, ingredienti
    disponibili e pianificazione.
-   Codice pubblicabile su GitHub, documentato, testato e installabile
    anche su altri host.

KitchenHub deve restare utile anche senza Alexa, senza AI e senza
servizi cloud proprietari.

## 2. Contesto hardware e vincoli noti

### Host

-   Mac: iMac Intel.
-   Periodo indicativo: 2013--2016.
-   Può rimanere acceso.
-   Modello esatto, CPU, RAM, versione macOS, tipo di disco e spazio
    libero **non sono ancora stati verificati**.
-   Non assumere che supporti le versioni correnti di Docker Desktop.
-   Preferire inizialmente un'installazione nativa leggera su macOS.
-   Prima di installare dipendenze, raccogliere le informazioni hardware
    e verificare la compatibilità delle versioni.

Comando diagnostico da eseguire manualmente sull'iMac:

``` bash
echo "=== MACOS ==="
sw_vers
echo "=== HARDWARE ==="
system_profiler SPHardwareDataType
echo "=== MEMORY ==="
sysctl -n hw.memsize
echo "=== DISK ==="
df -h /
```

Verificare anche se il disco è HDD, Fusion Drive o SSD. Non modificare o
aggiornare macOS senza aver prima valutato compatibilità e possibilità
di ripristino.

### Client tablet

-   Dispositivo: Amazon Kindle Fire, circa 8 anni.
-   Modello e versione Fire OS/Android non ancora noti.
-   Non assumere che possa installare app Android moderne, Google Play
    Services o ROM alternative.
-   Prima scelta: browser già disponibile e PWA responsive.
-   Verificare browser, supporto JavaScript, service worker, viewport,
    risoluzione e possibilità di mantenere lo schermo attivo.
-   La modalità kiosk e l'avvio automatico dipenderanno dal modello e
    dal sistema operativo.
-   Il tablet deve poter essere sostituito da qualsiasi browser moderno
    senza modificare il backend.

### Rete

-   Inizialmente solo LAN domestica.
-   Preferire Ethernet per l'iMac, se disponibile.
-   Riservare un IP all'iMac tramite DHCP reservation sul router.
-   Non esporre direttamente FastAPI o il Mac su Internet.
-   Il nome `kitchenhub.local` è un obiettivo, non un requisito
    garantito: verificare mDNS/Bonjour sulla rete. In alternativa usare
    IP riservato o DNS locale.
-   L'accesso remoto e le integrazioni cloud saranno progettati
    separatamente.

## 3. Principi architetturali

1.  **Client leggero:** il Kindle Fire visualizza la PWA e invia
    richieste HTTP; non ospita dati o servizi centrali.
2.  **Backend modulare, non microservizi:** iniziare con un'unica
    applicazione FastAPI organizzata per domini.
3.  **Local-first:** ricette, liste, preferenze e dati personali restano
    sull'iMac.
4.  **API-first:** tutte le funzioni importanti sono accessibili tramite
    API documentate.
5.  **Portabilità:** non legare il progetto a macOS o ad Amazon Fire.
6.  **Incrementale:** realizzare un MVP funzionante prima di integrare
    Alexa, AI e servizi musicali complessi.
7.  **Sicurezza per default:** niente segreti nel codice, niente porte
    Internet aperte, validazione degli input.
8.  **Testabilità:** logica di dominio separata da HTTP, storage e
    servizi esterni.

## 4. Architettura logica

``` text
                    LAN domestica
                         |
        +----------------+----------------+
        |                |                |
   Kindle Fire       Smartphone        PC/Tablet
   PWA / kiosk       Browser/PWA       Browser
        |                |                |
        +----------------+----------------+
                         |
                  HTTP / WebSocket
                         |
                 Reverse proxy (opz.)
                         |
                 FastAPI application
                         |
       +-----------------+------------------+
       |          |          |              |
    Recipes    Shopping     Music       Assistant
       |          |          |              |
       +----------+----------+--------------+
                         |
                 Repository layer
                         |
              SQLite + media storage
                         |
              Backup locale / esterno

Servizi esterni opzionali:
- Alexa Custom Skill / endpoint HTTPS
- Provider AI via API
- Spotify o altri provider compatibili
- Navidrome per libreria musicale locale
```

### Responsabilità

**PWA** - UI touch-first. - Navigazione tra Home, Ricette, Cucina, Spesa
e Musica. - Chiamate API. - Aggiornamento live della lista tramite
polling iniziale o WebSocket in una fase successiva. - Cache delle
risorse statiche e, dove possibile, delle ricette consultate. - Non
contenere segreti o credenziali di servizi esterni.

**FastAPI** - API REST versionate, preferibilmente sotto `/api/v1`. -
Validazione e normalizzazione dei dati. - Autorizzazione, quando
introdotta. - Coordinamento dei servizi di dominio. - Documentazione
OpenAPI. - Gestione errori coerente e logging.

**SQLite** - Database primario per i dati strutturati. - Un solo
processo applicativo iniziale, evitando scritture concorrenti non
coordinate. - Usare transazioni, foreign key e migrazioni. - Valutare
WAL mode dopo aver verificato il comportamento del backup. - Non salvare
il database nel repository Git.

**Media storage** - Immagini e file locali in una directory persistente
separata dal codice. - Conservare URL e attribuzione della fonte per le
immagini esterne. - Non scaricare o redistribuire contenuti protetti
senza autorizzazione.

## 5. Stack tecnologico proposto

  -----------------------------------------------------------------------
  Area                    Scelta iniziale         Note
  ----------------------- ----------------------- -----------------------
  Frontend                Angular + PWA           L'utente ha esperienza
                                                  Angular; verificare
                                                  versione compatibile
                                                  con browser del Fire

  Backend                 Python + FastAPI        API REST e OpenAPI

  Validazione             Pydantic                Schemi request/response

  ORM / accesso DB        SQLAlchemy 2.x          Oppure SQLModel se
                                                  motivato; scegliere una
                                                  sola strategia

  Database                SQLite                  Adeguato per uso
                                                  domestico e carico
                                                  iniziale

  Migrazioni              Alembic                 Migrazioni versionate

  Test backend            pytest                  Unit e integration test

  Test frontend           Angular testing stack   Test componenti e
                                                  servizi

  Packaging host          venv + launchd          Nativo macOS
                                                  inizialmente

  Reverse proxy           Caddy, opzionale        Solo dopo verifica
                                                  compatibilità macOS

  Musica locale           Navidrome, fase         Processo separato
                          successiva              

  CI                      GitHub Actions          Lint, test, build

  Versionamento           Git                     Commit piccoli e
                                                  descrittivi
  -----------------------------------------------------------------------

Non installare subito tutte le componenti. Prima identificare macOS,
RAM, CPU e storage. Bloccare le versioni delle dipendenze e documentare
quelle effettivamente testate.

### Docker

Docker Compose deve essere previsto per la portabilità futura, ma **non
deve essere un prerequisito dell'MVP sull'iMac**. Le versioni recenti di
Docker Desktop potrebbero non supportare la versione macOS disponibile
su un iMac di questa generazione.

Preparare in una fase successiva: - `Dockerfile` per backend. - Build
statica del frontend. - `compose.yaml` per backend, frontend/reverse
proxy e servizi opzionali. - Volumi persistenti espliciti. - Health
checks.

Non eseguire Docker Desktop né aggiornare macOS prima della verifica
della compatibilità.

## 6. Funzionalità e moduli

### 6.1 Dashboard Home

Schermata iniziale con: - Ora e data. - Accesso rapido alle funzioni. -
Ricetta eventualmente in preparazione. - Stato della riproduzione
musicale, se integrato. - Riepilogo lista della spesa. - Eventuali
promemoria.

La dashboard deve essere semplice, leggibile a distanza e usabile con
tocchi grandi.

### 6.2 Ricettario

Funzioni MVP: - Creazione, modifica e cancellazione di ricette. -
Titolo, descrizione, porzioni, tempi, difficoltà e categoria. -
Ingredienti strutturati con quantità e unità. - Procedimento suddiviso
in passaggi ordinati. - Note personali e valutazione. - Fonte originale
e URL. - Ricerca per titolo e categoria. - Ricette preferite.

#### Importazione da URL

Implementare una pipeline con priorità:

1.  Recuperare la pagina solo quando consentito dai termini e dalle
    policy del sito.
2.  Cercare dati strutturati `Recipe` in JSON-LD / Schema.org.
3.  Validare e normalizzare il contenuto.
4.  Mostrare una schermata di revisione prima del salvataggio.
5.  Conservare URL e nome della fonte.
6.  Se l'estrazione non è possibile, offrire inserimento manuale o
    incolla del testo.

Campi Schema.org utili: - `name` - `description` - `recipeIngredient` -
`recipeInstructions` - `prepTime` - `cookTime` - `totalTime` -
`recipeYield` - `recipeCategory` - `recipeCuisine` - `image` - `author`

Non progettare un crawler indiscriminato. Non aggirare paywall, login,
CAPTCHA o misure anti-bot. Rispettare robots.txt, condizioni d'uso e
copyright. Evitare di ripubblicare integralmente testi e immagini
protetti: il ricettario è principalmente un archivio personale, con
fonte e link alla pagina originale.

#### Generazione AI

In una fase successiva, un provider AI potrà: - Suggerire ricette a
partire dagli ingredienti disponibili. - Generare una bozza strutturata
di ricetta. - Proporre sostituzioni. - Aiutare a creare un menu
settimanale.

Le risposte AI devono essere sempre revisionabili prima di salvarle. Non
inviare dati personali o credenziali al provider. L'AI non deve essere
necessaria per consultare le ricette già archiviate.

### 6.3 Modalità cucina

Schermata dedicata: - Un passaggio alla volta. - Testo grande e alto
contrasto. - Pulsanti "Indietro" e "Avanti". - Timer associabili ai
passaggi. - Possibilità di mantenere visibile la ricetta durante il
timer. - Controlli touch ampi. - Evitare che lo schermo si spenga, se il
browser/OS lo consente; prevedere una soluzione manuale se Wake Lock API
non è supportata.

I timer devono funzionare lato client anche se il backend non è
raggiungibile, almeno per la sessione corrente. Valutare successivamente
la persistenza dei timer.

### 6.4 Ingredienti e inventario

Per l'MVP non serve un inventario domestico complesso. È sufficiente: -
Inserire ingredienti disponibili. - Quantità facoltativa. - Data di
scadenza facoltativa. - Ricerca ricette per ingredienti.

Distinguere chiaramente "ingrediente disponibile" da "ingrediente
presente nella lista della spesa".

### 6.5 Lista della spesa

Funzioni: - Una o più liste. - Aggiunta manuale. - Quantità e unità
facoltative. - Categorie (frutta, verdura, latticini, dispensa, ecc.). -
Spunta degli articoli acquistati. - Rimozione e ripristino. - Aggiunta
degli ingredienti mancanti da una ricetta. - Aggiornamento da più
dispositivi. - Condivisione domestica in una fase successiva.

Evitare duplicati evidenti, ma non unire automaticamente elementi con
unità o quantità incompatibili. Conservare il testo originale digitato
e, se necessario, una versione normalizzata per la ricerca.

Alexa e smartphone devono aggiornare lo stesso database centrale: non
mantenere copie separate della lista.

### 6.6 Musica

Obiettivo: il tablet è un controller, non necessariamente il dispositivo
che riproduce l'audio.

Fasi: 1. UI per radio internet e URL di stream. 2. Integrazione con una
libreria musicale locale tramite Navidrome, se desiderata. 3.
Integrazioni con provider come Spotify solo dopo aver verificato API,
autenticazione, disponibilità territoriale e requisiti dell'account.

Non assumere che una PWA possa avviare o controllare qualsiasi
dispositivo audio. Il controllo della riproduzione dipende dal provider
e dal dispositivo di destinazione.

Navidrome è un servizio separato, da installare solo dopo il
completamento dell'MVP e la verifica della compatibilità con il sistema
host.

### 6.7 Alexa

Alexa è un'integrazione opzionale e non deve bloccare il progetto.

Possibile approccio: - Alexa Custom Skill. - Intent per aggiungere,
rimuovere o leggere articoli della spesa. - Backend KitchenHub come
fonte dati unica. - Endpoint HTTPS pubblico e autenticato, oppure
architettura cloud relay appropriata. - Conferma vocale dell'operazione.

**Importante:** non assumere che le API della lista della spesa nativa
Alexa siano disponibili per applicazioni di terze parti. Progettare la
skill affinché modifichi direttamente la lista KitchenHub, non una lista
Amazon che potrebbe non essere accessibile.

Esempi di comandi desiderati: - "Aggiungi il latte alla lista
KitchenHub". - "Aggiungi due limoni alla spesa". - "Leggi la lista della
spesa". - "Segna il latte come acquistato", se il modello di interazione
Alexa lo consente.

Prima di implementare, verificare: - Disponibilità e lingua italiana di
Alexa Skills Kit per il caso d'uso. - Requisiti di pubblicazione e
account sviluppatore. - Endpoint HTTPS e autenticazione. - Limiti e
costi di eventuali servizi cloud. - Esperienza reale sui dispositivi
Echo disponibili.

Non esporre il backend locale direttamente a Internet. Valutare un
tunnel sicuro o un piccolo relay cloud; documentare il modello di
minaccia.

### 6.8 AI Assistant

Non eseguire un LLM sul Kindle Fire. Il tablet invia richieste al
backend; il backend può chiamare un provider esterno.

Casi d'uso: - "Cosa posso cucinare con questi ingredienti?" - "Trova
ricette senza un ingrediente specifico". - "Prepara la lista della spesa
per questa ricetta". - "Adatta le quantità a quattro persone". -
"Proponi un menu per la settimana".

L'assistente deve utilizzare strumenti interni con schema controllato.
Le operazioni di modifica (aggiungere o cancellare elementi, salvare
ricette) richiedono conferma dell'utente nella UI o una conferma vocale
esplicita.

## 7. Modello dati iniziale

Progettare un modello normalizzato ma non eccessivamente complesso.

Entità indicative:

### Recipe

-   `id`
-   `title`
-   `description`
-   `servings`
-   `prep_time_minutes`
-   `cook_time_minutes`
-   `difficulty`
-   `category`
-   `cuisine`
-   `source_url`
-   `source_name`
-   `image_path` (opzionale)
-   `rating` (opzionale)
-   `personal_notes`
-   `created_at`
-   `updated_at`

### Ingredient

-   `id`
-   `name`
-   `normalized_name` (opzionale)
-   `category` (opzionale)

### RecipeIngredient

-   `id`
-   `recipe_id`
-   `ingredient_id` (opzionale se il testo non è normalizzabile)
-   `display_name`
-   `quantity` (decimale nullable)
-   `unit`
-   `notes`
-   `sort_order`

### RecipeStep

-   `id`
-   `recipe_id`
-   `instruction`
-   `sort_order`
-   `timer_seconds` (nullable)

### ShoppingList

-   `id`
-   `name`
-   `created_at`
-   `updated_at`

### ShoppingItem

-   `id`
-   `list_id`
-   `display_name`
-   `normalized_name` (opzionale)
-   `quantity`
-   `unit`
-   `category`
-   `is_checked`
-   `notes`
-   `created_at`
-   `updated_at`

### PantryItem (fase successiva)

-   `id`
-   `display_name`
-   `quantity`
-   `unit`
-   `expiry_date`
-   `updated_at`

### User / Household (fase successiva)

Non implementare autenticazione multiutente complessa nell'MVP LAN.
Preparare però il modello per una futura famiglia/casa condivisa,
evitando di codificare un singolo utente in ogni funzione.

Usare UUID o ID interi coerenti. Definire timestamp in UTC nel database
e convertirli nella UI secondo il fuso locale.

## 8. API indicative

Prefisso: `/api/v1`.

### Health

-   `GET /health`

### Recipes

-   `GET /recipes`
-   `POST /recipes`
-   `GET /recipes/{recipe_id}`
-   `PUT /recipes/{recipe_id}`
-   `DELETE /recipes/{recipe_id}`
-   `POST /recipes/import-url`
-   `POST /recipes/{recipe_id}/duplicate`

### Ingredients

-   `GET /ingredients`
-   `GET /ingredients/search?q=...`

### Shopping

-   `GET /shopping-lists`
-   `POST /shopping-lists`
-   `GET /shopping-lists/{list_id}/items`
-   `POST /shopping-lists/{list_id}/items`
-   `PATCH /shopping-items/{item_id}`
-   `DELETE /shopping-items/{item_id}`
-   `POST /shopping-lists/{list_id}/from-recipe/{recipe_id}`

### Music (fase successiva)

-   `GET /music/status`
-   `GET /music/providers`
-   `POST /music/play`
-   `POST /music/pause`
-   `POST /music/next`

Le API devono usare schemi Pydantic, status code appropriati, messaggi
d'errore coerenti e validazione rigorosa. Non esporre direttamente
oggetti ORM.

## 9. UX e design

Direzione visiva: - Interfaccia moderna, pulita e domestica. - Priorità
alla leggibilità a distanza. - Touch target grandi (idealmente almeno
44--48 CSS px). - Navigazione semplice e persistente. - Modalità
chiara/scura, se non complica l'MVP. - Layout responsive da 7--10
pollici in su, ma funzionante anche su smartphone. - Nessun elemento
essenziale dipendente da hover. - Nessun popup invasivo durante la
modalità cucina.

Sezioni principali: 1. Home 2. Ricette 3. Cucina 4. Spesa 5. Musica 6.
Impostazioni

La UI deve mostrare errori comprensibili quando il backend non è
raggiungibile e conservare, se possibile, l'ultima schermata/ricetta
consultata.

## 10. Struttura repository proposta

``` text
kitchen-hub/
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── README.md
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── recipes/
│   │   │   ├── shopping/
│   │   │   ├── music/
│   │   │   └── assistant/
│   │   └── main.py
│   ├── tests/
│   ├── alembic/
│   ├── pyproject.toml
│   └── README.md
├── infrastructure/
│   ├── macos/
│   │   ├── launchd/
│   │   └── scripts/
│   ├── docker/
│   └── backup/
├── docs/
│   ├── architecture.md
│   ├── setup-macos.md
│   ├── kindle-fire-setup.md
│   ├── api.md
│   └── decisions/
├── .github/
│   └── workflows/
├── .env.example
├── .gitignore
├── LICENSE
├── CONTRIBUTING.md
└── README.md
```

È una struttura indicativa: non creare cartelle vuote senza una funzione
concreta. Mantenere il progetto semplice e aggiungere moduli quando
servono.

## 11. Configurazione e sicurezza

-   Configurazione tramite variabili d'ambiente e file `.env` non
    versionato.
-   Fornire `.env.example` senza segreti.
-   Non committare token Alexa, API key AI, credenziali musicali o
    password.
-   Validare URL importati e prevenire SSRF: bloccare localhost,
    indirizzi privati, link-local e destinazioni non consentite nel
    fetcher di ricette.
-   Imporre timeout e limiti di dimensione alle pagine importate.
-   Sanitizzare HTML e contenuti visualizzati.
-   Limitare CORS ai client previsti.
-   Non abilitare debug in produzione.
-   Proteggere le API di modifica da richieste non autorizzate anche
    sulla LAN, almeno con un token locale o una sessione.
-   Non mettere credenziali nel frontend.
-   Non esporre SQLite o directory media tramite accesso indiscriminato.
-   Usare HTTPS quando il traffico esce dalla LAN o quando richiesto
    dalle integrazioni.

## 12. Backup e ripristino

Directory dati proposta:

``` text
/Users/Shared/KitchenHub/
├── data/
│   └── kitchenhub.db
├── media/
│   ├── recipes/
│   └── music/
├── backups/
├── logs/
└── app/
```

Requisiti: - Backup automatico giornaliero del database con SQLite
Online Backup API o `sqlite3 .backup`, non una copia casuale del file
mentre è in scrittura. - Conservare almeno 14 backup giornalieri. -
Copia periodica su disco esterno. - Test documentato di ripristino. -
Backup della configurazione, ma mai dei segreti in chiaro nel
repository. - Non versionare dati personali o immagini private su
GitHub.

## 13. Esecuzione automatica su macOS

Per l'host nativo: - Creare un utente/contesto di esecuzione
appropriato. - Usare `launchd` per avviare il backend al login o al
boot, secondo le possibilità del sistema. - Separare stdout e stderr in
log rotanti o gestiti. - Configurare riavvio in caso di crash. - Non
usare `sudo` per eseguire l'applicazione se non strettamente
necessario. - Documentare come avviare, fermare e aggiornare il
servizio. - Configurare macOS per non andare in stop mentre il server
deve essere disponibile; lo schermo dell'iMac può spegnersi. - Non
disabilitare protezioni di sistema non necessarie.

## 14. Piano di sviluppo e milestone

### Milestone 0 --- Discovery host e tablet

-   Raccogliere output `sw_vers`, `system_profiler SPHardwareDataType`,
    memoria e `df -h`.
-   Verificare HDD/Fusion/SSD.
-   Identificare modello Kindle e Fire OS.
-   Verificare browser e accessibilità della rete.
-   Definire versioni compatibili di Python, Node.js e Angular.
-   Non installare o aggiornare nulla prima di questa verifica.

**Deliverable:** `docs/host-inventory.md` e
`docs/kindle-fire-compatibility.md`.

### Milestone 1 --- Skeleton

-   Creare repository.
-   Creare backend FastAPI.
-   Endpoint health.
-   Configurazione ambiente.
-   SQLite e migrazioni.
-   Test iniziali.
-   CI GitHub Actions.

**Deliverable:** backend avviabile e test automatici verdi.

### Milestone 2 --- PWA shell

-   Angular PWA.
-   Navigazione e layout responsive.
-   Home e gestione errori di rete.
-   Collegamento API.
-   Test frontend.

**Deliverable:** UI accessibile da browser sulla LAN.

### Milestone 3 --- Ricettario

-   CRUD ricette.
-   Ingredienti e passaggi.
-   Importazione JSON-LD.
-   Revisione manuale prima del salvataggio.
-   Ricerca e preferiti.

**Deliverable:** ricettario funzionante con dati persistenti.

### Milestone 4 --- Modalità cucina e spesa

-   Step-by-step.
-   Timer.
-   Lista della spesa.
-   Aggiunta ingredienti da ricetta.
-   Aggiornamento tra client.

**Deliverable:** MVP domestico utilizzabile quotidianamente.

### Milestone 5 --- Musica

-   Radio internet.
-   UI controller.
-   Valutazione Navidrome.
-   Eventuale integrazione provider esterni.

**Deliverable:** esperienza musicale separata e funzionante.

### Milestone 6 --- Alexa e AI

-   Verifica fattibilità Alexa italiana.
-   Skill e endpoint sicuro.
-   Comandi lista della spesa.
-   Provider AI configurabile.
-   Conferma esplicita per azioni che modificano dati.

**Deliverable:** integrazioni opzionali, senza dipendenza del core.

### Milestone 7 --- Release 1.0

-   Documentazione completa.
-   Setup pulito su un host di prova.
-   Backup e restore verificati.
-   CI completa.
-   Screenshot e demo.
-   Licenza e linee guida contributi.
-   Release GitHub.

## 15. GitHub e open source

Obiettivo: repository pubblico, con documentazione in inglese per
favorire contributi esterni. Il prodotto e l'interfaccia possono
inizialmente essere sviluppati in italiano, predisponendo
l'internazionalizzazione.

Elementi richiesti: - README con descrizione, screenshot, architettura e
installazione. - LICENSE (MIT è una possibile scelta, da confermare). -
CONTRIBUTING.md. - `.gitignore` per macOS, Python, Node e file locali. -
`.env.example`. - GitHub Actions per lint, test e build. - Issue
template e milestone. - Versioni e release semantiche quando il progetto
sarà stabile.

Commit piccoli, descrittivi e coerenti. Non attendere la fine per
pubblicare il codice: usare Git fin dal primo giorno. Se il repository è
pubblico, non inserire dati domestici, nomi, indirizzi, credenziali, log
o contenuti privati.

## 16. Criteri di accettazione dell'MVP

L'MVP è considerato pronto quando:

1.  Il backend parte sull'iMac senza Docker.
2.  Il frontend è raggiungibile dalla LAN.
3.  Il Kindle Fire riesce a visualizzare e usare le schermate
    principali.
4.  Una ricetta può essere creata, modificata, cercata e consultata.
5.  Una ricetta può essere importata da una pagina compatibile con
    Schema.org e revisionata prima del salvataggio.
6.  La modalità cucina permette di avanzare tra i passaggi e usare un
    timer.
7.  Gli articoli possono essere aggiunti, spuntati e rimossi dalla lista
    della spesa.
8.  I dati persistono dopo il riavvio.
9.  Esiste un backup verificabile e una procedura di ripristino.
10. I test backend e frontend sono eseguibili in CI.
11. Nessun segreto o dato privato è presente nel repository.

## 17. Istruzioni operative per Cursor

Agisci come senior software architect e senior full-stack engineer.
Aiuta a costruire KitchenHub in modo incrementale.

Regole di lavoro:

1.  **Non implementare tutto in una volta.** Segui le milestone e
    completa un incremento verificabile per volta.
2.  Prima di proporre installazioni sull'iMac, chiedi o usa l'inventario
    reale dell'host. Non assumere la versione macOS.
3.  Non assumere il modello del Kindle Fire: attendere i dati e
    verificare la compatibilità del browser.
4.  Non introdurre microservizi, Kubernetes o infrastrutture inutili.
5.  Mantieni separati dominio, API, persistenza e UI.
6.  Scrivi codice tipizzato, leggibile, con error handling e test.
7.  Per ogni feature, implementa test e aggiorna la documentazione.
8.  Non aggiungere dipendenze senza motivazione; verifica che siano
    compatibili con le versioni target.
9.  Non inventare API di Alexa o provider musicali: controlla
    documentazione e disponibilità prima di implementare.
10. Non inserire credenziali, dati personali o file locali nel
    repository.
11. Quando una decisione architetturale ha conseguenze durature,
    registra una breve ADR in `docs/decisions/`.
12. Prima di modificare file esistenti, ispeziona il repository e
    rispetta le convenzioni già presenti.
13. Alla fine di ogni incremento, riassumi file creati/modificati, test
    eseguiti, risultati e prossimo passo.
14. Se mancano informazioni necessarie, fai una domanda mirata invece di
    inventare valori.

### Primo task richiesto a Cursor

Non iniziare ancora a installare o generare l'intera applicazione.

1.  Ispeziona il repository corrente (se esiste).
2.  Crea una proposta breve di struttura iniziale e ADR per le scelte
    principali.
3.  Prepara una checklist per raccogliere:
    -   versione macOS e modello iMac;
    -   CPU, RAM, storage e tipo di disco;
    -   modello Kindle e versione Fire OS;
    -   browser disponibile sul Kindle;
    -   indirizzamento LAN e disponibilità Ethernet.
4.  Evidenzia eventuali rischi di compatibilità.
5.  Attendi la conferma prima di creare lo skeleton applicativo o
    installare software.

------------------------------------------------------------------------

## Decisioni ancora aperte

-   Modello esatto e versione macOS dell'iMac.
-   RAM e tipo di storage dell'iMac.
-   Modello esatto e versione Fire OS del Kindle.
-   Versione Angular e Node compatibili con il flusso di build scelto.
-   Nome host e IP riservato.
-   Navidrome e provider musicale effettivo.
-   Provider AI e relativo budget.
-   Fattibilità e modello di pubblicazione Alexa in italiano.
-   Licenza open source definitiva.
