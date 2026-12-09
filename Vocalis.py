import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
if sys .stdout is None :
    sys .stdout =open (os .devnull ,"w",encoding ="utf-8")
if sys .stderr is None :
    sys .stderr =open (os .devnull ,"w",encoding ="utf-8")
IN_EXE =getattr (sys ,"frozen",False )
BASE =getattr (sys ,"_MEIPASS",os .path .dirname (os .path .abspath (__file__ )))
CARTELLA_EXE =os .path .dirname (sys .executable )if IN_EXE else os .path .dirname (os .path .abspath (__file__ ))
os .environ ["PATH"]=BASE +os .pathsep +os .environ .get ("PATH","")
def risorsa (percorso ):
    return os .path .join (BASE ,percorso )
def percorso_modello (nome ):
    locale =risorsa (os .path .join ("modelli",nome ))
    return locale if os .path .isfile (os .path .join (locale ,"model.bin"))else nome
FILE_LOG_ERRORI =os .path .join (CARTELLA_EXE ,"vocalis_errori.log")
if os .environ .get ("SOTTOTITOLI_DECODER_HW")=="1":
    os .environ .pop ("QT_FFMPEG_DECODING_HW_DEVICE_TYPES",None )
else :
    os .environ ["QT_FFMPEG_DECODING_HW_DEVICE_TYPES"]="none"
from PySide6 .QtCore import (
Qt ,QEvent ,QLibraryInfo ,QLocale ,QPointF ,QRect ,QRectF ,QSizeF ,QSettings ,QThread ,QTimer ,
QTranslator ,QUrl ,Signal ,
)
from PySide6 .QtGui import (
QActionGroup ,QBrush ,QColor ,QFont ,QPainter ,QPainterPath ,QPalette ,QPen ,QPixmap ,
QPolygonF ,QKeySequence ,QShortcut ,
)
from PySide6 .QtGui import QAction as _QAction
from PySide6 .QtCore import QSize ,QObject
from PySide6 .QtGui import QFontMetricsF ,QIcon ,QTransform
from PySide6 .QtWidgets import QButtonGroup ,QSizePolicy
from PySide6 .QtWidgets import (
QApplication ,QMainWindow ,QWidget ,QFrame ,QVBoxLayout ,QHBoxLayout ,
QProgressBar ,QListWidget ,QTableWidgetItem ,QHeaderView ,QStackedWidget ,QMenu ,
QScrollArea ,QDialogButtonBox ,QFontComboBox ,QColorDialog ,QSlider ,QSplitter ,
QAbstractItemView ,QGridLayout ,QScrollBar ,QTabWidget ,QTextEdit ,
QGraphicsView ,QGraphicsScene ,QAbstractSlider ,QAbstractSpinBox ,
)
from PySide6 .QtWidgets import (
QLabel as _QLabel ,QPushButton as _QPushButton ,QComboBox as _QComboBox ,
QSpinBox as _QSpinBox ,QDoubleSpinBox as _QDoubleSpinBox ,QCheckBox as _QCheckBox ,
QToolButton as _QToolButton ,QTableWidget as _QTableWidget ,QFormLayout as _QFormLayout ,
QFileDialog as _QFileDialog ,QMessageBox as _QMessageBox ,QDialog as _QDialog ,
QLineEdit as _QLineEdit ,
)
try :
    from PySide6 .QtMultimedia import QAudioOutput ,QMediaPlayer
    from PySide6 .QtMultimediaWidgets import QGraphicsVideoItem
    MULTIMEDIA =os .environ .get ("SOTTOTITOLI_SENZA_ANTEPRIMA")!="1"
except Exception :
    MULTIMEDIA =False
    QAudioOutput =None
    QMediaPlayer =None
    QGraphicsVideoItem =None
NOME_APP ="Vocalis"
def _migra_impostazioni_vecchie ():
    try :
        nuove =QSettings (NOME_APP ,"App")
        if str (nuove .value ("migrato_dal_vecchio_nome",False )).lower ()in ("1","true","yes"):
            return
        vecchie =QSettings ("SottotitoliAutomatici","App")
        chiavi =vecchie .allKeys ()
        if chiavi and not nuove .allKeys ():
            for chiave in chiavi :
                nuove .setValue (chiave ,vecchie .value (chiave ))
        nuove .setValue ("migrato_dal_vecchio_nome",True )
        nuove .sync ()
    except Exception :
        pass
_migra_impostazioni_vecchie ()
_IMP_ANTEPRIMA =QSettings (NOME_APP ,"AppLeggero")
ANTEPRIMA_SPENTA_PER_CRASH =False
def _segno_anteprima (attivo ):
    _IMP_ANTEPRIMA .setValue ("anteprima_in_uso",bool (attivo ))
    _IMP_ANTEPRIMA .sync ()
def _vero (valore ):
    return str (valore ).lower ()in ("1","true","yes")
IMP_AVANZATE_BASE ={
"rifinisci_inizio":True ,
"soglia_silenzio_db":-40 ,
"margine_voce_ms":80 ,
"rifinisci_fine":True ,
"margine_fine_ms":120 ,
"anticipo_ms":0 ,
"vad":True ,
"vad_silenzio_ms":500 ,
"vad_soglia":0.5 ,
"vad_margine_ms":400 ,
"durata_min":0.0 ,
"pausa_min":0.0 ,
"cps_max":0 ,
"qualita":"equilibrato",
"condizione_precedente":False ,
"encoder":"cpu",
"crf":18 ,
"preset_video":"medium",
"srt_automatico":True ,
"cartella_modo":"ultima",
"cartella_fissa":"",
"tl_segui":True ,
"tl_zoom":0 ,
}
QUALITA_WHISPER ={"veloce":(1 ,1 ),"equilibrato":(5 ,5 ),"preciso":(10 ,5 )}
if MULTIMEDIA :
    if _vero (_IMP_ANTEPRIMA .value ("anteprima_in_uso",False )):
        ANTEPRIMA_SPENTA_PER_CRASH =True
        _IMP_ANTEPRIMA .remove ("anteprima_in_uso")
    _IMP_ANTEPRIMA .remove ("anteprima_spenta")
    _IMP_ANTEPRIMA .sync ()
LINGUA_UI ="it"
_traduttore_qt =None
_EN ={
"Ondeggiante":"Wavy",
"Componenti e modelli":"Components and models","Whisper (motori)":"Whisper (engines)",
"Modelli di trascrizione":"Transcription models","Altri componenti":"Other components",
"Argos Translate (traduzione)":"Argos Translate (translation)",
"Demucs (isola la voce)":"Demucs (voice isolation)",
"Installa":"Install","Installa tutto":"Install all","Installo...":"Installing...",
"In coda":"Queued","Controllo...":"Checking...","Installato":"Installed",
"Non incluso":"Not included","Installo {nome}...":"Installing {nome}...",
"Installa prima faster-whisper.":"Install faster-whisper first.",
"Questo componente non e' incluso nell'exe.":"This component is not included in the exe.",
"Installazione non riuscita:":"Installation failed:",
"Aspetta la fine della trascrizione.":"Wait for the transcription to finish.",
"Aspetta la fine dell'installazione.":"Wait for the installation to finish.",
"I modelli valgono per faster-whisper e whisperx. Con openai-whisper si scaricano al primo utilizzo.":
"Models are for faster-whisper and whisperx. openai-whisper downloads them on first use.",
"Italiano":"Italian","Inglese":"English","Spagnolo":"Spanish","Francese":"French",
"Tedesco":"German","Portoghese":"Portuguese","Russo":"Russian","Giapponese":"Japanese",
"Cinese":"Chinese","Arabo":"Arabic","Olandese":"Dutch","Polacco":"Polish",
"Turco":"Turkish","Automatica":"Automatic",
"tiny  -  velocissimo":"tiny  -  fastest",
"base  -  veloce":"base  -  fast",
"small  -  bilanciato":"small  -  balanced",
"medium  -  preciso":"medium  -  accurate",
"large-v3-turbo  -  preciso e veloce":"large-v3-turbo  -  accurate and fast",
"large-v3  -  massima precisione":"large-v3  -  maximum accuracy",
"faster-whisper (consigliato)":"faster-whisper (recommended)",
"openai-whisper (originale)":"openai-whisper (original)",
"whisperx (tempi parola precisi)":"whisperx (precise word timing)",
"Faster-whisper: veloce e leggero (consigliato). Whisperx: allinea ogni parola con un secondo modello per tempi piu' precisi "
"(utile per karaoke e parola singola), ma e' piu' pesante e scarica un modello per lingua la prima volta.":
"Faster-whisper: fast and light (recommended). Whisperx: aligns every word with a second model for more precise "
"timing (useful for karaoke and single word), but it is heavier and downloads one model per language the first time.",
"Allineo le parole con WhisperX (la prima volta scarica il modello della lingua)...":
"Aligning words with WhisperX (the first time it downloads the language model)...",
"Punto  .":"Period  .","Virgola  ,":"Comma  ,","Domanda  ?":"Question mark  ?",
"Esclamativo  !":"Exclamation mark  !","Due punti  :":"Colon  :",
"Punto e virgola  ;":"Semicolon  ;","Puntini  ...":"Ellipsis  ...",
"Virgolette  \" « »":"Quotes  \" « »","Parentesi  ( ) [ ]":"Brackets  ( ) [ ]",
"Trattini  – —":"Dashes  – —",
"Trascrivo...":"Transcribing...",
"Traduco...":"Translating...",
"Scarico il pacchetto di traduzione (solo la prima volta)...":
"Downloading the translation package (first time only)...",
"Cerco i silenzi...":"Looking for silences...",
"Creo il video con i sottotitoli...":"Creating the video with subtitles...",
"Demucs su GPU non riuscito, riprovo sulla CPU...":"Demucs failed on the GPU, retrying on the CPU...",
"Demucs non ha prodotto il file con la voce.":"Demucs did not produce the vocals file.",
"Isolo la voce con Demucs (puo' richiedere un po')...":
"Isolating the voice with Demucs (this may take a while)...",
"Carico il modello (la prima volta lo scarica)...":"Loading the model (it is downloaded the first time)...",
"GPU non utilizzabile, riprovo sulla CPU (piu' lento).":"GPU not usable, retrying on the CPU (slower).",
"L'audio e' gia' nella lingua di destinazione: salto la traduzione.":
"The audio is already in the target language: skipping the translation.",
"FFmpeg non trovato. Installalo con:  winget install ffmpeg":
"FFmpeg not found. Install it with:  winget install ffmpeg",
"FFmpeg non e' riuscito":"FFmpeg failed",
"frasi intere":"whole sentences",
"max {n} parola":"max {n} word","max {n} parole":"max {n} words",
"max {n} caratteri":"max {n} characters",
"Verticale 1080x1920 (Shorts, TikTok)":"Vertical 1080x1920 (Shorts, TikTok)",
"Orizzontale 1920x1080":"Horizontal 1920x1080","Quadrato 1080x1080":"Square 1080x1080",
"&File":"&File","&Lunghezza":"&Length","&Punteggiatura":"&Punctuation",
"&Strumenti":"&Tools","&Tema":"&Theme",
"Aggiungi file...":"Add files...","Aggiungi cartella...":"Add folder...",
"Apri progetto...":"Open project...","Salva progetto...":"Save project...","Esci":"Quit",
"Frasi intere":"Whole sentences","1 parola alla volta":"1 word at a time",
"2 parole":"2 words","3 parole (stile Shorts)":"3 words (Shorts style)","5 parole":"5 words",
"Max 20 caratteri":"Max 20 characters","Max 32 caratteri":"Max 32 characters",
"Max 42 caratteri (classico)":"Max 42 characters (classic)",
"Tieni tutta la punteggiatura":"Keep all punctuation",
"Solo ? e !  (stile Shorts)":"Only ? and !  (Shorts style)",
"Togli tutta la punteggiatura":"Remove all punctuation",
"Togli . , ; : a fine sottotitolo":"Remove . , ; : at the end of the subtitle",
"Glossario delle correzioni...":"Corrections glossary...",
"Applica il glossario alla trascrizione aperta":"Apply the glossary to the open transcription",
"Trova e sostituisci...":"Find and replace...","Rileva silenzi...":"Detect silences...",
"Chiaro":"Light","Scuro":"Dark","Di sistema":"System",
"Trascrizione":"Transcription","Impostazioni":"Settings",
"Editor":"Editor","File":"File","Stile":"Style",
"Annulla":"Undo","Ripeti":"Redo","Copia":"Copy","Incolla":"Paste","Trova":"Find",
"Dividi":"Split","Unisci":"Merge","Elimina":"Delete","Dubbi":"Review",
"Vai a questo punto del video":"Go to this point in the video",
"Incolla al cursore":"Paste at the cursor",
"Modifiche non salvate":"Unsaved changes",
"Ci sono modifiche non salvate. Chiudere lo stesso?":"There are unsaved changes. Close anyway?",
"Salta alla prossima riga da controllare":"Jump to the next line to review",
"Annulla l'ultima modifica (Ctrl+Z)":"Undo the last change (Ctrl+Z)",
"Ripeti la modifica annullata (Ctrl+Y)":"Redo the undone change (Ctrl+Y)",
"Copia il sottotitolo scelto (Ctrl+C)":"Copy the selected subtitle (Ctrl+C)",
"Incolla al cursore della timeline (Ctrl+V)":"Paste at the timeline cursor (Ctrl+V)",
"Trova e sostituisci (Ctrl+H)":"Find and replace (Ctrl+H)",
"Dividi il sottotitolo scelto a meta' (Ctrl+K)":"Split the selected subtitle in half (Ctrl+K)",
"Unisci il sottotitolo scelto con il successivo (Ctrl+J)":"Merge the selected subtitle with the next (Ctrl+J)",
"Elimina il sottotitolo scelto (Canc)":"Delete the selected subtitle (Del)",
"Mostra o nascondi il pannello Stile":"Show or hide the Style panel",
"Non c'e' una riga successiva da unire":"There is no next line to merge",
"Servono almeno due parole per dividere la riga":"Two words are needed to split the line",
"Righe unite (Ctrl+Z per annullare)":"Lines merged (Ctrl+Z to undo)",
"Riga divisa (Ctrl+Z per annullare)":"Line split (Ctrl+Z to undo)",
"Riga eliminata (Ctrl+Z per annullare)":"Line deleted (Ctrl+Z to undo)",
"Tasto destro su un sottotitolo: menu di modifica  ·  Spazio: play/pausa  ·  Canc: elimina  ·  "
"Ctrl+C / X / V: copia, taglia, incolla  ·  Ctrl+K / J: dividi, unisci  ·  Ctrl+Z / Y: annulla, ripeti":
"Right-click a subtitle: edit menu  ·  Space: play/pause  ·  Del: delete  ·  "
"Ctrl+C / X / V: copy, cut, paste  ·  Ctrl+K / J: split, merge  ·  Ctrl+Z / Y: undo, redo",
"1 · Scegli i file":"1 · Choose the files",
"Trascina qui i tuoi video o audio":"Drag your videos or audio here",
"Scegli file...":"Choose files...","Svuota":"Clear","2 · Opzioni":"2 · Options",
"nomi, giochi, nickname (opzionale)":"names, games, nicknames (optional)",
"Traduci i sottotitoli":"Translate the subtitles","Modello":"Model",
"Lingua audio":"Audio language","Parole speciali":"Special words","Traduci in":"Translate to",
"3 · Formato dei sottotitoli":"3 · Subtitle format",
"Massimo di parole":"Maximum words","Massimo di caratteri":"Maximum characters",
"Spunta quello che vuoi tenere: il resto viene tolto.":"Check what you want to keep: the rest is removed.",
"Punteggiatura":"Punctuation",
"Vale per i nuovi file. Per una trascrizione gia' fatta, premi Applica.":
"Applies to new files. For a transcription already done, press Apply.",
"Applica alla trascrizione aperta":"Apply to the open transcription",
"Usa GPU NVIDIA (molto piu' veloce)":"Use NVIDIA GPU (much faster)",
"Isola la voce (Demucs)":"Isolate the voice (Demucs)",
"Toglie musica ed effetti del gioco prima di trascrivere: piu' lento, ma aiuta molto la precisione":
"Removes music and game effects before transcribing: slower, but it helps accuracy a lot",
"Motore":"Engine","Traduzione":"Translation","Registro":"Log",
"Impostazioni avanzate":"Advanced settings","Trascrivi":"Transcribe",
"Trascrizione in corso...":"Transcription in progress...",
"da trascrivere":"to transcribe",
"Chiudi tutto":"Close all",
"Chiude clip, sottotitoli e timeline per ripartire con un'altra clip":
"Closes clips, subtitles and timeline so you can start over with another clip",
"Clip pronta: premi Trascrivi per creare i sottotitoli":
"Clip ready: press Transcribe to create the subtitles",
"Chiudo tutte le clip e i sottotitoli? Quello che non hai salvato (SRT, progetto o video) andra' perso.":
"Close all clips and subtitles? Anything you haven't saved (SRT, project or video) will be lost.",
"Tutto chiuso: scegli un'altra clip.":"Everything closed: choose another clip.",
"Aspetta la fine del lavoro in corso, poi potrai chiudere tutto.":
"Wait for the current job to finish, then you can close everything.",
"Prima trascrivi la clip: non ci sono ancora sottotitoli.":
"Transcribe the clip first: there are no subtitles yet.",
"Prima trascrivi la clip: poi potrai cambiare la lunghezza.":
"Transcribe the clip first: then you can change the length.",
"Aggiungi un file per iniziare":"Add a file to get started",
"Sottotitoli":"Subtitles","Originale":"Original",
"I sottotitoli compariranno qui\n\nAggiungi un video a sinistra e premi Trascrivi":
"Subtitles will appear here\n\nAdd a video on the left and press Transcribe",
"Inizio":"Start","Fine":"End","Testo":"Text",
"Prossima da controllare":"Next to check","Copia testo":"Copy text","Esporta":"Export",
"Sottotitoli (.srt)...":"Subtitles (.srt)...","Solo testo (.txt)...":"Text only (.txt)...",
"Sottotitoli stilizzati (.ass)...":"Styled subtitles (.ass)...",
"Video con sottotitoli (.mp4)...":"Video with subtitles (.mp4)...",
"Anteprima non disponibile":"Preview not available","Pausa":"Pause",
"Timeline":"Timeline","Adatta":"Fit","Nessun audio":"No audio",
"Carico audio e miniature...":"Loading audio and thumbnails...",
"Audio e miniature non disponibili (serve FFmpeg)":
"Audio and thumbnails not available (FFmpeg required)",
"La timeline compare qui\n\nTrascrivi un video per vederla.":
"The timeline appears here\n\nTranscribe a video to see it.",
"Ctrl + rotella: zoom  ·  trascina un sottotitolo per spostarlo, i suoi bordi per cambiarne la durata":
"Ctrl + wheel: zoom  ·  drag a subtitle to move it, its edges to change its length",
"Stili pronti":"Ready-made styles","Personalizza":"Customize",
"Verde/Rosso":"Green/Red","Fine frase":"Sentence end",
"Corsivo":"Italic","Sfondo":"Background","Sfondo dietro il testo":"Background behind the text",
"Colore dello sfondo":"Background color","Opacita' dello sfondo":"Background opacity",
"Colori delle parole":"Word colors",
"Colora le parole chiave (verdi e rosse)":"Color keywords (green and red)",
"Colore verde":"Green color","Colore rosso":"Red color",
"Parole verdi":"Green words","Parole rosse":"Red words",
"Non colorare":"Don't color",
"Ultima parola di ogni frase":"Last word of each sentence",
"Ultima parola di ogni sottotitolo":"Last word of each subtitle",
"Colore fine frase":"Sentence-end color",
"Colora i numeri":"Color numbers","Colore dei numeri":"Number color",
"Scrivi le parole separate da una virgola: maiuscole e punteggiatura non contano.":
"Write the words separated by commas: capitals and punctuation don't matter.",
"Standard":"Standard","Giallo":"Yellow","Rimbalzo":"Bounce",
"Shorts":"Shorts","Neon":"Neon",
"Classico bold":"Classic bold","Impatto giallo":"Yellow impact","Karaoke riquadro":"Box karaoke",
"Etichetta bianca":"White label","Neon ciano":"Cyan neon","Gaming inclinato":"Tilted gaming",
"Parola singola":"Single word",
"Personalizzato":"Custom",
"Impatto":"Slam","Scorrimento":"Slide","Sfarfallio neon":"Neon flicker",
"Una parola alla volta":"One word at a time","Inclinazione":"Tilt",
"Riquadro sulla parola evidenziata":"Box on the highlighted word",
"Colore del riquadro":"Box color",
"Glow":"Glow","Glow rosso":"Red glow","Glow neon":"Neon glow",
"Bagliore (glow)":"Glow","Effetto bagliore":"Glow effect",
"Colore del bagliore":"Glow color",
"Il bagliore prende il colore della parola":"Glow takes the word's color","Intensita' del bagliore":"Glow intensity","Opacita' del bagliore":"Glow opacity",
"Alto":"Top","Centro":"Center","Basso":"Bottom","Sinistra":"Left","Destra":"Right",
"Animazione":"Animation","Nessuna":"None","Pop":"Pop","Dissolvenza":"Fade","Salita":"Rise",
"Altre opzioni":"More options","Allineamento":"Alignment","Durata animazione":"Animation length",
"Posizione orizzontale":"Horizontal position","Posizione verticale":"Vertical position",
"Ripristina stile base":"Reset to default style",
"Puoi anche trascinare il testo nell'anteprima del video.":"You can also drag the text in the video preview.",
"Anteprima del sottotitolo":"Subtitle preview",
"Nessuna traccia audio":"No audio track",
"Ctrl + rotella: zoom · trascina i sottotitoli per spostarli e i bordi per cambiarne la durata\nSpazio: play/pausa · Canc: elimina · Ctrl+C / X / V: copia, taglia, incolla · Ctrl+Z: annulla · Ctrl+Y: ripeti":
"Ctrl + wheel: zoom · drag subtitles to move them and their edges to change their length\nSpace: play/pause · Del: delete · Ctrl+C / X / V: copy, cut, paste · Ctrl+Z: undo · Ctrl+Y: redo",
"Niente da annullare":"Nothing to undo","Niente da ripetere":"Nothing to redo",
"Annullato":"Undone","Ripetuto":"Redone",
"Seleziona prima un sottotitolo":"Select a subtitle first",
"Sottotitolo eliminato (Ctrl+Z per annullare)":"Subtitle deleted (Ctrl+Z to undo)",
"Sottotitolo tagliato":"Subtitle cut","Sottotitolo copiato":"Subtitle copied",
"Sottotitolo incollato":"Subtitle pasted",
"Non c'e' spazio qui: sposta il cursore in un punto libero":"No room here: move the cursor to a free spot",
"Niente da incollare: copia prima un sottotitolo":"Nothing to paste: copy a subtitle first",
"Precisione dei tempi":"Timing accuracy","Regole di lettura":"Reading rules",
"Qualita' di trascrizione":"Transcription quality","Esportazione":"Export","Timeline":"Timeline",
"Rifinisci l'inizio con il rilevamento della voce":"Refine the start using voice detection",
"Se Whisper fa partire un sottotitolo mentre ancora non si parla, l'inizio viene portato sull'attacco reale della voce.":
"If Whisper starts a subtitle while nobody is speaking yet, its start is moved to where the voice really begins.",
"Soglia di silenzio":"Silence threshold","Margine prima della voce":"Margin before the voice",
"Anticipo / ritardo globale":"Global advance / delay","Nessuno":"None",
"Rilevamento del parlato (VAD)":"Speech detection (VAD)",
"Salta i silenzi durante la trascrizione":"Skip silences while transcribing",
"Pausa minima":"Minimum pause","Soglia del parlato":"Speech threshold",
"Margine attorno al parlato":"Margin around speech",
"Il rilevamento del parlato vale solo con faster-whisper. Le modifiche valgono dalla prossima trascrizione.":
"Speech detection only works with faster-whisper. Changes apply from the next transcription.",
"Durata minima":"Minimum length","Pausa minima tra sottotitoli":"Minimum gap between subtitles",
"Velocita' massima di lettura":"Maximum reading speed","Disattivata":"Off",
"La durata minima allunga i sottotitoli troppo brevi solo se c'e' spazio. Le righe piu' veloci del limite vengono segnalate come da controllare. Valgono per le nuove trascrizioni e quando ridividi i sottotitoli.":
"Minimum length extends very short subtitles only if there is room. Lines faster than the limit are flagged for review. Applies to new transcriptions and when you re-split the subtitles.",
"Precisione":"Accuracy","Veloce":"Fast","Equilibrata":"Balanced","Precisa (piu' lenta)":"Accurate (slower)",
"Ricorda il testo precedente (discorsi lunghi e continui)":"Remember the previous text (long, continuous speech)",
"Con 'Ricorda il testo precedente' il testo ha piu' contesto, ma Whisper puo' ripetere frasi o propagare un errore.":
"With 'Remember the previous text' Whisper has more context, but it may repeat phrases or carry an error forward.",
"Codifica video":"Video encoding","GPU NVIDIA (NVENC, piu' veloce)":"NVIDIA GPU (NVENC, faster)",
"Qualita' video (CRF)":"Video quality (CRF)","Velocita' di codifica":"Encoding speed",
"Molto veloce":"Very fast","Lenta (file piu' piccolo)":"Slow (smaller file)",
"CRF piu' basso = qualita' migliore e file piu' grande (18 e' quasi senza perdite). La velocita' vale solo per la codifica su CPU; se la GPU non e' disponibile si usa la CPU.":
"Lower CRF = better quality and a larger file (18 is almost lossless). Speed only applies to CPU encoding; if the GPU is not available the CPU is used.",
"Salva l'SRT accanto al video dopo la trascrizione":"Save the SRT next to the video after transcribing",
"Cartella proposta":"Suggested folder","Ricorda l'ultima usata":"Remember the last one used",
"Accanto al video":"Next to the video","Cartella fissa":"Fixed folder","Scegli...":"Choose...",
"Il cursore segue il video durante la riproduzione":"The cursor follows the video during playback",
"Zoom all'apertura":"Zoom on open","Tutto il video":"Whole video","30 secondi":"30 seconds",
"1 minuto":"1 minute","3 minuti":"3 minutes","10 minuti":"10 minutes",
"Il tasto 'Adatta' mostra sempre tutto il video.":"The 'Fit' button always shows the whole video.",
"Fatto! Usa Esporta SRT per salvare i sottotitoli.":"Done! Use Export SRT to save the subtitles.",
"Rifinisco l'inizio dei sottotitoli con la voce...":"Refining subtitle starts using the voice...",
"Nessun inizio da correggere.":"No starts to fix.",
"Nessuna fine da correggere.":"No ends to fix.",
"Rifinisco inizio e fine dei sottotitoli con la voce...":"Refining subtitle starts and ends using the voice...",
"Rifinisci anche la fine con il rilevamento della voce":"Also refine the end using voice detection",
"Se un sottotitolo resta acceso nel silenzio dopo che si e' smesso di parlare, la fine viene riportata dove la voce si ferma. Funziona meglio con 'Isola la voce'.":
"If a subtitle stays on during the silence after speech has stopped, its end is moved back to where the voice stops. Works best with 'Isolate the voice'.",
"Margine dopo la voce":"Margin after the voice",
"Codifica su GPU non disponibile: riprovo sulla CPU (piu' lento).":"GPU encoding not available: retrying on the CPU (slower).",
"Aspetto del testo":"Text appearance","Contorno e ombra":"Outline and shadow",
"Posizione e formato":"Position and format",
"Esporta MP4":"Export MP4","Esporta SRT":"Export SRT",
"Salva il video con i sottotitoli (scegli dove)":"Save the video with subtitles (choose where)",
"Salva i sottotitoli in un file .srt (scegli dove)":"Save the subtitles as an .srt file (choose where)",
"Esportazione video in corso...":"Exporting video...",
"C'e' gia' un'esportazione in corso.":"An export is already in progress.",
"Scegli un nome diverso da quello del video originale.":"Choose a name different from the original video.",
"Audio in preparazione…":"Preparing audio…",
"Lingua del programma":"Program language","Lingua":"Language","Aspetto":"Appearance","Tema":"Theme",
"Cambia subito la lingua dei menu, dei pulsanti e dei messaggi.":
"Changes the language of menus, buttons and messages right away.",
"Lingua cambiata.":"Language changed.",
"Glossario delle correzioni":"Corrections glossary",
"Se Whisper scrive la parola a sinistra, la sostituisco con quella a destra in ogni nuova trascrizione. Maiuscole e minuscole non contano.":
"If Whisper writes the word on the left, I replace it with the one on the right in every new transcription. Upper and lower case do not matter.",
"Se scrive":"If it writes","Scrivi invece":"Write instead",
"Aggiungi riga":"Add row","Rimuovi riga":"Remove row",
"Trova e sostituisci":"Find and replace","Distingui maiuscole e minuscole":"Match case",
"Sostituisci tutto":"Replace all","Trova":"Find","Sostituisci con":"Replace with",
"1 riga modificata":"1 row changed","Scegli il colore":"Choose the color",
"% dell'altezza":"% of the height","secondi":"seconds",
"parole":"words","caratteri":"characters",
"Grassetto":"Bold","Tutto maiuscolo":"All caps","Al centro":"Center","In alto":"Top",
"In basso":"Bottom","Evidenzia la parola mentre viene detta":"Highlight the word as it is spoken",
"Formato del video":"Video format","Dimensione":"Size","Colore del testo":"Text color",
"Colore evidenziato":"Highlight color","Colore del contorno":"Outline color",
"Spessore contorno":"Outline thickness","Ombra":"Shadow","Posizione":"Position",
"Distanza dal bordo":"Distance from the edge",
"Rileva silenzi":"Detect silences",
"Silenzi (le parti da tagliare)":"Silences (the parts to cut)",
"Parlato (le parti da tenere)":"Speech (the parts to keep)",
"Piu' la soglia e' bassa (es. -45 dB), meno silenzi trova.\nIl file CSV ha tempi in secondi e in HH:MM:SS.mmm.":
"The lower the threshold (e.g. -45 dB), the fewer silences it finds.\nThe CSV file has times in seconds and in HH:MM:SS.mmm.",
"Considera silenzio sotto":"Treat as silence below","Silenzio lungo almeno":"Silence at least",
"Scegli uno o piu' file":"Choose one or more files",
"Video e audio (*.mp4 *.mov *.mkv *.avi *.webm *.mp3 *.wav *.m4a)":
"Video and audio (*.mp4 *.mov *.mkv *.avi *.webm *.mp3 *.wav *.m4a)",
"Applica lunghezza":"Apply format",
"Hai modificato dei testi a mano: ridividendo i sottotitoli le modifiche andranno perse. Continuare?":
"You edited some texts by hand: splitting the subtitles again will lose your changes. Continue?",
"Scegli una cartella":"Choose a folder","Cartella":"Folder",
"Includere anche le sottocartelle?":"Include subfolders too?",
"Salva progetto":"Save project","Apri progetto":"Open project",
"Progetto sottotitoli (*.sottotitoli)":"Subtitles project (*.sottotitoli)",
"Esporta ASS":"Export ASS","Sottotitoli stilizzati (*.ass)":"Styled subtitles (*.ass)",
"Stile dei sottotitoli (.ass)":"Subtitle style (.ass)",
"Stile dei sottotitoli nel video":"Subtitle style in the video",
"Salva il video":"Save the video","Scegli il video":"Choose the video",
"Salva l'elenco":"Save the list",
"Esporta SRT":"Export SRT","Sottotitoli (*.srt)":"Subtitles (*.srt)",
"Esporta testo":"Export text","Testo (*.txt)":"Text (*.txt)",
"Vai a questo punto del video":"Go to this point in the video",
"Unisci con la riga successiva":"Merge with the next row",
"Dividi la riga a meta'":"Split the row in half","Elimina la riga":"Delete the row",
"Fatto! SRT salvato accanto al video.":"Done! SRT saved next to the video.",
"Errore":"Error",
"Nessun video o audio in quella cartella.":"No video or audio in that folder.",
"Non c'e' ancora niente da salvare.":"There is nothing to save yet.",
"Il glossario e' vuoto: aggiungi delle regole da Strumenti.":
"The glossary is empty: add some rules from Tools.",
"Prima trascrivi qualcosa.":"Transcribe something first.",
"Il video originale non si trova piu' dove era.":"The original video is no longer where it was.",
"Testo copiato negli appunti.":"Text copied to the clipboard.",
"Audio: {lingua}":"Audio: {lingua}","Traduzione: {lingua}":"Translation: {lingua}",
"{n} righe ({descr})":"{n} rows ({descr})",
"{n} da controllare (evidenziate)":"{n} to check (highlighted)",
}
_EN_REGOLE =[
(r"^Allineamento delle parole non disponibile \((.*)\): uso i tempi di frase\.$",
"Word alignment not available ({0}): using sentence timing."),
(r"^Nessun pacchetto di traduzione per (.+) -> (.+)$","No translation package for {0} -> {1}"),
(r"^Voce: (.+)$","Voice: {0}"),
(r"^Inizio corretto in (\d+) punti\.$","Start fixed in {0} places."),
(r"^Rifinitura dell'inizio saltata: (.+)$","Start refinement skipped: {0}"),
(r"^Fine corretta in (\d+) punti\.$","End fixed in {0} places."),
(r"^Rifinitura dei tempi saltata: (.+)$","Timing refinement skipped: {0}"),
(r"^Demucs non e' riuscito: (.+)$","Demucs failed: {0}"),
(r"^Manca un modulo\. Installalo con:  pip install (.+)$",
"A module is missing. Install it with:  pip install {0}"),
(r"^(\d+) righe modificate$","{0} rows changed"),
(r"^(\d+) file pronto: premi Trascrivi$","{0} file ready: press Transcribe"),
(r"^(\d+) file pronti: premi Trascrivi$","{0} files ready: press Transcribe"),
(r"^Fatto: (.+)\. SRT aggiornati\.$","Done: {0}. SRT files updated."),
(r"^Trascrivo (.+)  \(in coda: (\d+)\)$","Transcribing {0}  (queued: {1})"),
(r"^Progetto salvato: (.+)$","Project saved: {0}"),
(r"^Progetto non valido: (.+)$","Invalid project: {0}"),
(r"^Aperte (\d+) trascrizioni\.$","Opened {0} transcriptions."),
(r"^Glossario salvato: (\d+) regole\.$","Glossary saved: {0} rules."),
(r"^Glossario applicato: (\d+) righe corrette\.$","Glossary applied: {0} rows corrected."),
(r"^Esportato: (.+)$","Exported: {0}"),
(r"^Video creato: (.+)$","Video created: {0}"),
(r"^Trovati (\d+) intervalli, salvati nel file CSV\.$","Found {0} intervals, saved in the CSV file."),
]
TRADUZIONI ={"en":(_EN ,[(re .compile (m ),t )for m ,t in _EN_REGOLE ])}
NOMI_LINGUE_UI =[("Italiano","it"),("English","en")]
def T (testo ,**kw ):
    if isinstance (testo ,str )and LINGUA_UI in TRADUZIONI :
        dizionario ,regole =TRADUZIONI [LINGUA_UI ]
        nucleo =testo .strip ()
        if testo in dizionario :
            testo =dizionario [testo ]
        elif nucleo in dizionario :
            testo =testo .replace (nucleo ,dizionario [nucleo ],1 )
        else :
            for modello ,sostituto in regole :
                m =modello .match (testo )
                if m :
                    testo =sostituto .format (*m .groups ())
                    break
    return testo .format (**kw )if kw else testo
def risolvi_lingua (scelta ):
    if scelta =="sistema":
        return "it"if QLocale .system ().name ().lower ().startswith ("it")else "en"
    return scelta if scelta in ("it","en")else "it"
def imposta_lingua (codice ):
    global LINGUA_UI ,_traduttore_qt
    LINGUA_UI =codice
    app =QApplication .instance ()
    if app is None :
        return
    if _traduttore_qt is not None :
        app .removeTranslator (_traduttore_qt )
        _traduttore_qt =None
    if codice !="en":
        traduttore =QTranslator ()
        cartella =QLibraryInfo .path (QLibraryInfo .LibraryPath .TranslationsPath )
        if traduttore .load (f"qtbase_{codice }",cartella ):
            app .installTranslator (traduttore )
            _traduttore_qt =traduttore
def nome_lingua (codice ):
    return T (NOMI_LINGUE .get (codice ,codice ))
def _prima_tradotta (argomenti ):
    if argomenti and isinstance (argomenti [0 ],str ):
        return (T (argomenti [0 ]),)+tuple (argomenti [1 :])
    return tuple (argomenti )
class QLabel (_QLabel ):
    def __init__ (self ,*a ,**k ):
        super ().__init__ (*_prima_tradotta (a ),**k )
    def setText (self ,testo ):
        super ().setText (T (testo ))
class QPushButton (_QPushButton ):
    def __init__ (self ,*a ,**k ):
        super ().__init__ (*_prima_tradotta (a ),**k )
    def setText (self ,testo ):
        super ().setText (T (testo ))
class QCheckBox (_QCheckBox ):
    def __init__ (self ,*a ,**k ):
        super ().__init__ (*_prima_tradotta (a ),**k )
    def setText (self ,testo ):
        super ().setText (T (testo ))
    def setToolTip (self ,testo ):
        super ().setToolTip (T (testo ))
class QToolButton (_QToolButton ):
    def setText (self ,testo ):
        super ().setText (T (testo ))
class QAction (_QAction ):
    def __init__ (self ,*a ,**k ):
        super ().__init__ (*_prima_tradotta (a ),**k )
    def setText (self ,testo ):
        super ().setText (T (testo ))
class QComboBox (_QComboBox ):
    def addItem (self ,*a ,**k ):
        super ().addItem (*_prima_tradotta (a ),**k )
    def addItems (self ,elenco ):
        super ().addItems ([T (x )for x in elenco ])
    def setItemText (self ,indice ,testo ):
        super ().setItemText (indice ,T (testo ))
class QSpinBox (_QSpinBox ):
    def setSuffix (self ,testo ):
        super ().setSuffix (T (testo ))
class QDoubleSpinBox (_QDoubleSpinBox ):
    def setSuffix (self ,testo ):
        super ().setSuffix (T (testo ))
class QLineEdit (_QLineEdit ):
    def setPlaceholderText (self ,testo ):
        super ().setPlaceholderText (T (testo ))
class QTableWidget (_QTableWidget ):
    def setHorizontalHeaderLabels (self ,etichette ):
        super ().setHorizontalHeaderLabels ([T (e )for e in etichette ])
class QFormLayout (_QFormLayout ):
    def addRow (self ,*a ):
        super ().addRow (*_prima_tradotta (a ))
class QDialog (_QDialog ):
    def setWindowTitle (self ,testo ):
        super ().setWindowTitle (T (testo ))
def _tutte_tradotte (argomenti ):
    return [T (x )if isinstance (x ,str )else x for x in argomenti ]
class QMessageBox (_QMessageBox ):
    @staticmethod
    def question (*a ,**k ):
        return _QMessageBox .question (*_tutte_tradotte (a ),**k )
class QFileDialog (_QFileDialog ):
    @staticmethod
    def getOpenFileName (*a ,**k ):
        return _QFileDialog .getOpenFileName (*_tutte_tradotte (a ),**k )
    @staticmethod
    def getOpenFileNames (*a ,**k ):
        return _QFileDialog .getOpenFileNames (*_tutte_tradotte (a ),**k )
    @staticmethod
    def getSaveFileName (*a ,**k ):
        return _QFileDialog .getSaveFileName (*_tutte_tradotte (a ),**k )
    @staticmethod
    def getExistingDirectory (*a ,**k ):
        return _QFileDialog .getExistingDirectory (*_tutte_tradotte (a ),**k )
LINGUE ={
"Italiano":"it","Inglese":"en","Spagnolo":"es","Francese":"fr",
"Tedesco":"de","Portoghese":"pt","Russo":"ru","Giapponese":"ja",
"Cinese":"zh","Arabo":"ar","Olandese":"nl","Polacco":"pl",
"Turco":"tr",
}
NOMI_LINGUE ={codice :nome for nome ,codice in LINGUE .items ()}
MODELLI =[
("tiny  -  velocissimo","tiny"),
("base  -  veloce","base"),
("small  -  bilanciato","small"),
("medium  -  preciso","medium"),
("large-v3-turbo  -  preciso e veloce","large-v3-turbo"),
("large-v3  -  massima precisione","large-v3"),
]
MOTORI =[
("faster-whisper (consigliato)","faster"),
("openai-whisper (originale)","openai"),
("whisperx (tempi parola precisi)","whisperx"),
]
PACCHETTI_PIP ={
"faster_whisper":"faster-whisper",
"whisper":"openai-whisper",
"whisperx":"whisperx",
"argostranslate":"argostranslate",
"demucs":"demucs",
}
ESTENSIONI_MEDIA ={".mp4",".mov",".mkv",".avi",".webm",".mp3",".wav",".m4a"}
PUNTEGGIATURA =[
("punto","Punto  ."),
("virgola","Virgola  ,"),
("domanda","Domanda  ?"),
("esclamativo","Esclamativo  !"),
("duepunti","Due punti  :"),
("puntoevirgola","Punto e virgola  ;"),
("puntini","Puntini  ..."),
("virgolette","Virgolette  \" « »"),
("parentesi","Parentesi  ( ) [ ]"),
("trattini","Trattini  – —"),
]
_PATTERN_PUNTEGGIATURA ={
"puntini":r"\.{2,}|…",
"punto":r"(?<!\d)\.|\.(?!\d)",
"virgola":r"(?<!\d),|,(?!\d)",
"duepunti":r"(?<!\d):|:(?!\d)",
"puntoevirgola":r";",
"domanda":r"[?¿]",
"esclamativo":r"[!¡]",
"virgolette":r"[\"“”«»„]",
"parentesi":r"[()\[\]{}]",
"trattini":r"[–—]|(?<=\s)-(?=\s)|^-\s|\s-$",
}
PUNTEGGIATURA_BASE ={"tieni":{chiave :True for chiave ,_ in PUNTEGGIATURA },"fine_riga":False }
NO_WINDOW =getattr (subprocess ,"CREATE_NO_WINDOW",0 )
COLORI_CHIARO =dict (
sfondo ="#f4f4f6",card ="#ffffff",base ="#ffffff",alt ="#f5f5f8",
testo ="#18181b",tenue ="#71717a",bordo ="#dcdce2",
accento ="#2563eb",errore ="#dc2626",
)
COLORI_SCURO =dict (
sfondo ="#131316",card ="#1c1c21",base ="#18181c",alt ="#202026",
testo ="#ececf1",tenue ="#9a9aa6",bordo ="#35353d",
accento ="#3b82f6",errore ="#f87171",
)
SOGLIA_RIGA =-0.6
SOGLIA_PAROLA =0.30
_cache_modelli ={}
def formatta_tempo (secondi ):
    totale_ms =round (secondi *1000 )
    ore ,resto =divmod (totale_ms ,3_600_000 )
    minuti ,resto =divmod (resto ,60_000 )
    sec ,ms =divmod (resto ,1000 )
    return f"{ore :02}:{minuti :02}:{sec :02},{ms :03}"
def scrivi_sicuro (percorso ,contenuto ):
    percorso =Path (percorso )
    fd ,tmp =tempfile .mkstemp (dir =percorso .parent ,suffix =".tmp")
    try :
        with os .fdopen (fd ,"w",encoding ="utf-8")as f :
            f .write (contenuto )
        os .replace (tmp ,percorso )
    finally :
        if os .path .exists (tmp ):
            os .remove (tmp )
def testo_srt (blocchi ):
    return "".join (f"{n }\n{formatta_tempo (i )} --> {formatta_tempo (f )}\n{testo }\n\n"
    for n ,(i ,f ,testo ,*_ )in enumerate (blocchi ,1 ))
def scrivi_srt (blocchi ,percorso ):
    scrivi_sicuro (percorso ,testo_srt (blocchi ))
def salva_srt_automatico (blocchi ,percorso ):
    percorso =Path (percorso )
    if percorso .is_file ()and percorso .read_text (encoding ="utf-8",errors ="replace")!=testo_srt (blocchi ):
        copia ,n =percorso .with_name (percorso .name +".bak"),1
        while copia .exists ():
            n +=1
            copia =percorso .with_name (f"{percorso .name }.bak{n }")
        shutil .copy2 (percorso ,copia )
    scrivi_srt (blocchi ,percorso )
_PROCESSI =set ()
_IN_CHIUSURA =False
def ferma_processi ():
    global _IN_CHIUSURA
    _IN_CHIUSURA =True
    for proc in list (_PROCESSI ):
        if proc .poll ()is None :
            if os .name =="nt":
                subprocess .run (["taskkill","/F","/T","/PID",str (proc .pid )],
                capture_output =True ,creationflags =NO_WINDOW )
            else :
                proc .kill ()
def carica_modello (motore ,nome ,usa_gpu ,opzioni =None ):
    chiave =(motore ,nome ,usa_gpu ,repr (sorted (opzioni .items ()))if opzioni else None )
    if chiave in _cache_modelli :
        return _cache_modelli [chiave ]
    if motore =="whisperx":
        import whisperx
        nome =percorso_modello (nome )
        for k in [k for k in _cache_modelli if k [0 ]=="whisperx"]:
            del _cache_modelli [k ]
        try :
            import gc
            gc .collect ()
            import torch
            if torch .cuda .is_available ():
                torch .cuda .empty_cache ()
        except Exception :
            pass
        if usa_gpu :
            try :
                modello =whisperx .load_model (nome ,"cuda",compute_type ="float16",asr_options =opzioni )
            except Exception :
                modello =whisperx .load_model (nome ,"cuda",compute_type ="int8_float16",asr_options =opzioni )
        else :
            modello =whisperx .load_model (nome ,"cpu",compute_type ="int8",asr_options =opzioni )
    elif motore =="faster":
        from faster_whisper import WhisperModel
        nome =percorso_modello (nome )
        if usa_gpu :
            try :
                modello =WhisperModel (nome ,device ="cuda",compute_type ="float16")
            except Exception :
                modello =WhisperModel (nome ,device ="cuda",compute_type ="int8_float16")
        else :
            modello =WhisperModel (nome ,device ="cpu",compute_type ="int8")
    else :
        import whisper
        if nome =="large-v3-turbo":
            nome ="turbo"
        modello =whisper .load_model (nome ,device ="cuda"if usa_gpu else "cpu")
    _cache_modelli [chiave ]=modello
    return modello
def errore_gpu (e ):
    testo =str (e ).lower ()
    parole =("cuda","cublas","cudnn","out of memory","cannot be loaded","driver")
    return any (p in testo for p in parole )
def crea_segmento (inizio ,fine ,testo ,parole ,avg_logprob ):
    if parole :
        inizio ,fine =parole [0 ][0 ],parole [-1 ][1 ]
    riga_dubbia =avg_logprob <SOGLIA_RIGA
    dubbio =riga_dubbia or any (p [3 ]<SOGLIA_PAROLA for p in parole )
    return {"inizio":inizio ,"fine":fine ,"testo":testo .strip (),
    "parole":parole ,"dubbio":dubbio ,"riga_dubbia":riga_dubbia }
def clip_vuota (video ):
    return {"video":str (video ),"orig":[],"trad":None ,"codice_orig":None ,
    "codice_dest":None ,"modo":"frase","limite":0 ,"segmenti":[],
    "segmenti_trad":None ,"modificata":False ,"vuota":True }
def e_clip_vuota (t ):
    return bool (t .get ("vuota"))and not t ["orig"]and not t .get ("modificata")
def carica_audio_16k (percorso ):
    import numpy as np
    comando =[trova_ffmpeg (),"-nostdin","-i",str (percorso ),"-f","s16le","-ac","1","-ar","16000","-"]
    r =subprocess .run (comando ,capture_output =True ,creationflags =NO_WINDOW )
    if r .returncode !=0 :
        raise RuntimeError ("Impossibile leggere l'audio: "+r .stderr .decode (errors ="ignore")[-200 :])
    return np .frombuffer (r .stdout ,np .int16 ).astype (np .float32 )/32768.0
def _parole_whisperx (parole ,inizio_seg ,fine_seg ):
    voci =[(w .get ("start"),w .get ("end"),str (w .get ("word","")).strip (),w .get ("score"))for w in parole ]
    voci =[v for v in voci if v [2 ]]
    risultato ,precedente =[],float (inizio_seg )
    for i ,(a ,b ,testo ,punteggio )in enumerate (voci ):
        a =float (a )if a is not None else precedente
        if b is not None :
            b =float (b )
        else :
            b =next ((float (x [0 ])for x in voci [i +1 :]if x [0 ]is not None ),float (fine_seg ))
        b =max (a ,b )
        risultato .append ((a ,b ," "+testo ,float (punteggio )if punteggio is not None else 1.0 ))
        precedente =b
    return risultato
def trascrivi_whisperx (modello ,video ,imp ,messaggio ,progresso ):
    import inspect
    import whisperx
    def controlla (p ,base ,peso ):
        if _IN_CHIUSURA :
            raise RuntimeError ("Operazione interrotta")
        progresso (min (99 ,int (base +float (p )*peso /100 )))
    audio =carica_audio_16k (video )
    lotto =8 if imp ["gpu"]else 4
    argomenti ={"batch_size":lotto ,"language":imp .get ("lingua")or None }
    if "progress_callback"in inspect .signature (modello .transcribe ).parameters :
        argomenti ["progress_callback"]=lambda p :controlla (p ,0 ,70 )
    else :
        progresso (-1 )
    risultato =modello .transcribe (audio ,**argomenti )
    lingua =risultato ["language"]
    originali =risultato ["segments"]
    for o in originali :
        if o ["text"].strip ():
            messaggio ("\u200b"+o ["text"].strip ())
    dispositivo ="cuda"if imp ["gpu"]else "cpu"
    allineati =None
    try :
        messaggio ("Allineo le parole con WhisperX (la prima volta scarica il modello della lingua)...")
        chiave =("whisperx-align",lingua ,dispositivo )
        if chiave not in _cache_modelli :
            _cache_modelli [chiave ]=whisperx .load_align_model (language_code =lingua ,device =dispositivo )
        modello_a ,metadati =_cache_modelli [chiave ]
        extra ={}
        if "progress_callback"in inspect .signature (whisperx .align ).parameters :
            extra ["progress_callback"]=lambda p :controlla (p ,70 ,29 )
        allineati =whisperx .align (originali ,modello_a ,metadati ,audio ,dispositivo ,
        return_char_alignments =False ,**extra )["segments"]
    except Exception as e :
        if _IN_CHIUSURA or (imp ["gpu"]and errore_gpu (e )):
            raise
        messaggio (f"Allineamento delle parole non disponibile ({e }): uso i tempi di frase.")
    def confidenza (inizio ,fine ):
        migliore ,massimo =0.0 ,0.0
        for o in originali :
            sovrapposto =min (fine ,o ["end"])-max (inizio ,o ["start"])
            if sovrapposto >massimo :
                massimo =sovrapposto
                try :
                    migliore =float (o .get ("avg_logprob",0.0 ))
                except (TypeError ,ValueError ):
                    migliore =0.0
        return migliore
    segmenti =[]
    for s in (allineati if allineati is not None else originali ):
        testo =s ["text"].strip ()
        if not testo :
            continue
        inizio ,fine =float (s ["start"]),float (s ["end"])
        parole =_parole_whisperx (s ["words"],inizio ,fine )if allineati is not None and s .get ("words")else []
        segmenti .append (crea_segmento (inizio ,fine ,testo ,parole ,confidenza (inizio ,fine )))
    return segmenti ,lingua
def trascrivi (video ,imp ,messaggio ,progresso ):
    prompt =imp ["vocabolario"].strip ()or None
    beam ,best_of =QUALITA_WHISPER .get (imp .get ("qualita","equilibrato"),(5 ,5 ))
    condizione =bool (imp .get ("condizione_precedente",False ))
    opzioni =({"beam_size":beam ,"best_of":best_of ,"condition_on_previous_text":condizione ,
    "initial_prompt":prompt }if imp ["motore"]=="whisperx"else None )
    modello =carica_modello (imp ["motore"],imp ["modello"],imp ["gpu"],opzioni )
    messaggio ("Trascrivo...")
    segmenti =[]
    if imp ["motore"]=="whisperx":
        return trascrivi_whisperx (modello ,video ,imp ,messaggio ,progresso )
    if imp ["motore"]=="faster":
        generatore ,info =modello .transcribe (
        video ,
        language =imp ["lingua"],
        beam_size =beam ,
        best_of =best_of ,
        condition_on_previous_text =condizione ,
        initial_prompt =prompt ,
        word_timestamps =True ,
        vad_filter =bool (imp .get ("vad",True )),
        vad_parameters =dict (
        threshold =float (imp .get ("vad_soglia",0.5 )),
        min_silence_duration_ms =int (imp .get ("vad_silenzio_ms",500 )),
        speech_pad_ms =int (imp .get ("vad_margine_ms",400 ))),
        )
        for s in generatore :
            if _IN_CHIUSURA :
                raise RuntimeError ("Operazione interrotta")
            parole =[(w .start ,w .end ,w .word ,w .probability )for w in (s .words or [])]
            segmenti .append (crea_segmento (s .start ,s .end ,s .text ,parole ,s .avg_logprob ))
            messaggio ("\u200b"+s .text .strip ())
            if info .duration :
                progresso (min (99 ,int (s .end /info .duration *100 )))
        return segmenti ,info .language
    progresso (-1 )
    risultato =modello .transcribe (
    video ,
    language =imp ["lingua"],
    beam_size =beam ,
    best_of =best_of ,
    condition_on_previous_text =condizione ,
    initial_prompt =prompt ,
    word_timestamps =True ,
    fp16 =imp ["gpu"],
    )
    for s in risultato ["segments"]:
        parole =[(w ["start"],w ["end"],w ["word"],w ["probability"])
        for w in s .get ("words",[])]
        segmenti .append (crea_segmento (s ["start"],s ["end"],s ["text"],parole ,s ["avg_logprob"]))
        messaggio ("\u200b"+s ["text"].strip ())
    return segmenti ,risultato ["language"]
def traduci_argos (testi ,da ,a ,messaggio ):
    import argostranslate .package as pacchetti
    import argostranslate .translate as traduttore
    def coppia_installata ():
        lingue ={l .code :l for l in traduttore .get_installed_languages ()}
        if da not in lingue or a not in lingue :
            return False
        return lingue [da ].get_translation (lingue [a ])is not None
    if not coppia_installata ():
        messaggio ("Scarico il pacchetto di traduzione (solo la prima volta)...")
        pacchetti .update_package_index ()
        disponibili =pacchetti .get_available_packages ()
        def installa (x ,y ):
            p =next ((p for p in disponibili
            if p .from_code ==x and p .to_code ==y ),None )
            if p is None :
                return False
            pacchetti .install_from_path (p .download ())
            return True
        if not installa (da ,a ):
            if not (installa (da ,"en")and installa ("en",a )):
                raise RuntimeError (f"Nessun pacchetto di traduzione per {da } -> {a }")
    messaggio ("Traduco...")
    return [traduttore .translate (t ,da ,a )for t in testi ]
def dividi (parole ,modo ,limite ):
    gruppi =[]
    inizio =0
    while inizio <len (parole ):
        if modo =="parole":
            fine =min (len (parole ),inizio +limite )
        else :
            fine =inizio +1
            lunghezza =len (parole [inizio ])
            while fine <len (parole )and lunghezza +1 +len (parole [fine ])<=limite :
                lunghezza +=1 +len (parole [fine ])
                fine +=1
        gruppi .append ((inizio ,fine ))
        inizio =fine
    return gruppi
def descrivi_lunghezza (modo ,limite ):
    if modo =="parole":
        return T ("max {n} parola"if limite ==1 else "max {n} parole",n =limite )
    if modo =="caratteri":
        return T ("max {n} caratteri",n =limite )
    return T ("frasi intere")
def suffisso_lunghezza (modo ,limite ):
    if modo =="parole":
        return f"_{limite }parole"
    if modo =="caratteri":
        return f"_{limite }car"
    return ""
def _blocchi_base (segmenti ,modo ,limite ):
    blocchi =[]
    for s in segmenti :
        if modo =="frase":
            blocchi .append ([s ["inizio"],s ["fine"],s ["testo"],s ["dubbio"]])
        elif s ["parole"]:
            p =s ["parole"]
            testi =[x [2 ].strip ()for x in p ]
            for a ,b in dividi (testi ,modo ,limite ):
                gruppo =p [a :b ]
                testo ="".join (x [2 ]for x in gruppo ).strip ()
                dubbio =s ["riga_dubbia"]or any (x [3 ]<SOGLIA_PAROLA for x in gruppo )
                blocchi .append ([gruppo [0 ][0 ],gruppo [-1 ][1 ],testo ,dubbio ])
        else :
            parole =s ["testo"].split ()
            testi =[" ".join (parole [a :b ])for a ,b in dividi (parole ,modo ,limite )]
            if not testi :
                continue
            totale =sum (len (t )for t in testi )or 1
            durata =s ["fine"]-s ["inizio"]
            t0 =s ["inizio"]
            for testo in testi :
                t1 =t0 +durata *len (testo )/totale
                blocchi .append ([t0 ,t1 ,testo ,s ["dubbio"]])
                t0 =t1
    return blocchi
def pulisci_testo (testo ,punteggiatura ):
    tieni =punteggiatura ["tieni"]
    if tieni .get ("puntini",True ):
        testo =re .sub (_PATTERN_PUNTEGGIATURA ["puntini"],"\ue000",testo )
    for chiave ,modello in _PATTERN_PUNTEGGIATURA .items ():
        if not tieni .get (chiave ,True ):
            testo =re .sub (modello ," ",testo )
    return re .sub (r"\s+"," ",testo .replace ("\ue000","...")).strip ()
def togli_fine_riga (testo ):
    return re .sub (r"[.,;:…\s]+$","",testo .strip ())
def pulisci_segmenti (segmenti ,punteggiatura ):
    nuovi =[]
    for s in segmenti :
        parole =[]
        for w in s ["parole"]:
            testo =pulisci_testo (w [2 ].strip (),punteggiatura )
            if testo :
                parole .append ((w [0 ],w [1 ],(" "if w [2 ].startswith (" ")else "")+testo ,*w [3 :]))
        nuovi .append (dict (s ,testo =pulisci_testo (s ["testo"],punteggiatura ),parole =parole ))
    return nuovi
def rifinisci_inizi (segmenti ,silenzi ,margine =0.08 ):
    if not silenzi :
        return 0
    silenzi =sorted (silenzi )
    cambiate =0
    def nuovo_inizio (a ,b ):
        for sa ,sb in silenzi :
            if sa -0.001 <=a <sb :
                if sb <b -0.05 :
                    return min (max (a ,sb -margine ),b -0.05 )
                return a
            if sa >a :
                break
        return a
    for seg in segmenti :
        if seg .get ("parole"):
            nuove =[]
            for a ,b ,testo ,prob in seg ["parole"]:
                a2 =nuovo_inizio (a ,b )
                cambiate +=a2 >a
                nuove .append ((a2 ,b ,testo ,prob ))
            seg ["parole"]=nuove
            seg ["inizio"]=nuove [0 ][0 ]
        else :
            a2 =nuovo_inizio (seg ["inizio"],seg ["fine"])
            cambiate +=a2 >seg ["inizio"]
            seg ["inizio"]=a2
    return cambiate
def rifinisci_fini (segmenti ,silenzi ,margine =0.12 ):
    if not silenzi :
        return 0
    silenzi =sorted (silenzi )
    cambiate =0
    def nuova_fine (a ,b ):
        for sa ,sb in silenzi :
            if sb <a :
                continue
            if sa >=b :
                break
            if b <=sb +0.10 :
                if sa >a +0.05 :
                    return max (a +0.05 ,min (b ,sa +margine ))
                return b
        return b
    for seg in segmenti :
        if seg .get ("parole"):
            nuove =[]
            for a ,b ,testo ,prob in seg ["parole"]:
                b2 =nuova_fine (a ,b )
                cambiate +=b2 <b -0.001
                nuove .append ((a ,b2 ,testo ,prob ))
            seg ["parole"]=nuove
            seg ["fine"]=nuove [-1 ][1 ]
        else :
            b2 =nuova_fine (seg ["inizio"],seg ["fine"])
            cambiate +=b2 <seg ["fine"]-0.001
            seg ["fine"]=b2
    return cambiate
def sposta_segmenti (segmenti ,secondi ):
    for seg in segmenti :
        seg ["inizio"]=max (0.0 ,seg ["inizio"]+secondi )
        seg ["fine"]=max (seg ["inizio"],seg ["fine"]+secondi )
        seg ["parole"]=[(max (0.0 ,a +secondi ),max (0.0 ,b +secondi ),w ,p )
        for a ,b ,w ,p in seg .get ("parole",[])]
def applica_regole_tempi (blocchi ,regole ):
    if not regole :
        return
    durata_min =float (regole .get ("durata_min")or 0 )
    pausa_min =float (regole .get ("pausa_min")or 0 )
    cps_max =float (regole .get ("cps_max")or 0 )
    for i ,b in enumerate (blocchi ):
        limite =blocchi [i +1 ][0 ]-pausa_min if i +1 <len (blocchi )else float ("inf")
        if durata_min and b [1 ]-b [0 ]<durata_min :
            b [1 ]=min (b [0 ]+durata_min ,max (b [1 ],limite ))
        if pausa_min and b [1 ]>limite and limite >b [0 ]+0.05 :
            b [1 ]=limite
        if cps_max :
            durata =b [1 ]-b [0 ]
            if durata >0 and len (b [2 ].replace ("\n"," "))/durata >cps_max :
                b [3 ]=True
def blocchi_da_segmenti (segmenti ,modo ,limite ,regole =None ,punteggiatura =None ,tempi =None ):
    if punteggiatura :
        segmenti =pulisci_segmenti (segmenti ,punteggiatura )
    blocchi =_blocchi_base (segmenti ,modo ,limite )
    if punteggiatura and punteggiatura .get ("fine_riga"):
        for b in blocchi :
            b [2 ]=togli_fine_riga (b [2 ])
    if regole :
        applica_regole_ai_blocchi (blocchi ,regole )
    blocchi [:]=[b for b in blocchi if b [2 ].strip ()]
    applica_regole_tempi (blocchi ,tempi )
    return blocchi
def applica_glossario (testo ,regole ):
    for da ,a in regole :
        da =da .strip ()
        if da :
            modello =re .compile (r"(?<!\w)"+re .escape (da )+r"(?!\w)",re .IGNORECASE )
            testo =modello .sub (lambda m ,a =a :a ,testo )
    return testo
def applica_regole_ai_blocchi (blocchi ,regole ):
    cambiate =0
    for b in blocchi :
        nuovo =applica_glossario (b [2 ],regole )
        if nuovo !=b [2 ]:
            b [2 ]=nuovo
            cambiate +=1
    return cambiate
def sostituisci_in_blocchi (blocchi ,cerca ,sostituisci ,maiuscole =False ):
    if not cerca :
        return 0
    modello =re .compile (re .escape (cerca ),0 if maiuscole else re .IGNORECASE )
    cambiate =0
    for b in blocchi :
        nuovo =modello .sub (lambda m :sostituisci ,b [2 ])
        if nuovo !=b [2 ]:
            b [2 ]=nuovo
            b [3 ]=False
            cambiate +=1
    return cambiate
def unisci_blocchi (blocchi ,i ):
    if i <0 or i +1 >=len (blocchi ):
        return False
    a ,b =blocchi [i ],blocchi [i +1 ]
    blocchi [i ]=[a [0 ],b [1 ],(a [2 ]+" "+b [2 ]).strip (),a [3 ]or b [3 ]]
    del blocchi [i +1 ]
    return True
def dividi_blocco (blocchi ,i ):
    parole =blocchi [i ][2 ].split ()
    if len (parole )<2 :
        return False
    totale =len (" ".join (parole ))
    migliore ,distanza =1 ,None
    for k in range (1 ,len (parole )):
        d =abs (len (" ".join (parole [:k ]))-totale /2 )
        if distanza is None or d <distanza :
            migliore ,distanza =k ,d
    prima =" ".join (parole [:migliore ])
    dopo =" ".join (parole [migliore :])
    inizio ,fine ,_ ,dubbio =blocchi [i ]
    taglio =inizio +(fine -inizio )*len (prima )/(len (prima )+len (dopo ))
    blocchi [i :i +1 ]=[[inizio ,taglio ,prima ,dubbio ],[taglio ,fine ,dopo ,dubbio ]]
    return True
def blocco_attivo (blocchi ,secondi ):
    for i ,b in enumerate (blocchi ):
        if b [0 ]<=secondi <b [1 ]:
            return i
    return -1
def espandi_percorsi (percorsi ,ricorsivo =False ):
    trovati =[]
    for p in percorsi :
        percorso =Path (p )
        if percorso .is_dir ():
            elementi =percorso .rglob ("*")if ricorsivo else percorso .iterdir ()
            trovati +=[str (f )for f in sorted (elementi )
            if f .is_file ()and f .suffix .lower ()in ESTENSIONI_MEDIA ]
        elif percorso .is_file ():
            trovati .append (str (percorso ))
    return trovati
RISOLUZIONI ={
"Verticale 1080x1920 (Shorts, TikTok)":(1080 ,1920 ),
"Orizzontale 1920x1080":(1920 ,1080 ),
"Quadrato 1080x1080":(1080 ,1080 ),
}
STILE_ASS_BASE ={
"risoluzione":"Verticale 1080x1920 (Shorts, TikTok)",
"font":"Arial","dimensione":4.5 ,
"colore":"#FFFFFF","evidenzia":"#FFD800","contorno":"#000000",
"spessore":9 ,"ombra":3 ,
"grassetto":True ,"maiuscolo":True ,
"posizione":"basso","margine":18 ,
"pos_x":50.0 ,"pos_y":86.0 ,
"allineamento":"centro",
"animazione":"nessuna",
"durata_animazione":240 ,
"karaoke":False ,
"colora_parole":False ,
"parole_verdi":"sì, vero, bene, ottimo, perfetto, vinto, vincere, vittoria, soldi, gratis, "
"facile, migliore, yes, win, won, free, easy, best, good",
"parole_rosse":"no, mai, morto, morire, perso, perdere, errore, male, peggio, difficile, "
"impossibile, pericolo, never, dead, lose, lost, bad, wrong, worst, hard",
"col_verde":"#3DDC57","col_rosso":"#FF3B3B",
"colora_fine":"nessuna",
"col_fine":"#FFD800",
"colora_numeri":False ,"col_numeri":"#7DF9FF",
"corsivo":False ,
"sfondo":False ,"col_sfondo":"#000000","opacita_sfondo":70 ,
"glow":False ,"col_glow":"#FFFFFF","intensita_glow":50 ,
"glow_come_testo":False ,
"opacita_glow":100 ,
"rotazione":0.0 ,
"una_parola":False ,
"riquadro_parola":False ,
"col_riquadro_parola":"#7C3AED",
}
SFARFALLIO =[(0.0 ,0.0 ),(0.22 ,1.0 ),(0.36 ,0.25 ),(0.58 ,1.0 ),(0.74 ,0.5 ),(1.0 ,1.0 )]
def visibilita_sfarfallio (f ):
    for (f0 ,v0 ),(f1 ,v1 )in zip (SFARFALLIO ,SFARFALLIO [1 :]):
        if f <=f1 :
            return v0 +(v1 -v0 )*(f -f0 )/(f1 -f0 )
    return 1.0
REGOLE_COLORE_SPENTE ={"colora_parole":False ,"colora_fine":"nessuna","colora_numeri":False }
ACCESSORI_SPENTI =dict (REGOLE_COLORE_SPENTE ,corsivo =False ,sfondo =False ,glow =False ,
glow_come_testo =False ,opacita_glow =100 ,rotazione =0.0 ,una_parola =False ,
riquadro_parola =False )
def colore_ass (esadecimale ):
    h =esadecimale .lstrip ("#")
    return f"&H00{h [4 :6 ]}{h [2 :4 ]}{h [0 :2 ]}".upper ()
def colore_ass_alpha (esadecimale ,opacita ):
    h =esadecimale .lstrip ("#")
    alfa =round (255 *(100 -max (0 ,min (100 ,int (opacita ))))/100 )
    return f"&H{alfa :02X}{h [4 :6 ]}{h [2 :4 ]}{h [0 :2 ]}".upper ()
def colore_tag (esadecimale ):
    h =esadecimale .lstrip ("#")
    return f"&H{h [4 :6 ]}{h [2 :4 ]}{h [0 :2 ]}&".upper ()
def tempo_ass (secondi ):
    cs =round (secondi *100 )
    ore ,resto =divmod (cs ,360000 )
    minuti ,resto =divmod (resto ,6000 )
    sec ,cent =divmod (resto ,100 )
    return f"{ore }:{minuti :02}:{sec :02}.{cent :02}"
def pulisci_parola (parola ):
    return re .sub (r"[^\w']+","",parola .lower ())
def lista_parole (testo ):
    return {pulisci_parola (x )for x in re .split (r"[,;\n]+",testo or "")if pulisci_parola (x )}
def colori_parole (parole ,stile ):
    vuoto =[None ]*len (parole )
    if not (stile .get ("colora_parole")or stile .get ("colora_fine","nessuna")!="nessuna"
    or stile .get ("colora_numeri")):
        return vuoto
    s =dict (STILE_ASS_BASE ,**stile )
    verdi =lista_parole (s ["parole_verdi"])if s ["colora_parole"]else set ()
    rosse =lista_parole (s ["parole_rosse"])if s ["colora_parole"]else set ()
    risultati =[]
    for i ,parola in enumerate (parole ):
        pulita =pulisci_parola (parola )
        coda =pulita .split ("'")[-1 ]
        ultima =i ==len (parole )-1
        if pulita in rosse or coda in rosse :
            colore =s ["col_rosso"]
        elif pulita in verdi or coda in verdi :
            colore =s ["col_verde"]
        elif ((s ["colora_fine"]=="frase"
        and re .search (r"[.!?…]+[\"'”’»)\]]*$",parola ))
        or (s ["colora_fine"]=="sottotitolo"and ultima )):
            colore =s ["col_fine"]
        elif s ["colora_numeri"]and any (c .isdigit ()for c in pulita ):
            colore =s ["col_numeri"]
        else :
            colore =None
        risultati .append (colore )
    return risultati
def testo_colorato (testo ,maiuscolo ,colori ,colore_base ):
    pezzi ,k =[],0
    ripristina ="{\\c"+colore_tag (colore_base )+"}"
    for token in re .split (r"(\s+)",testo ):
        if not token :
            continue
        if token .isspace ():
            pezzi .append (testo_ass (token ,maiuscolo ))
            continue
        colore =colori [k ]if k <len (colori )else None
        k +=1
        if colore :
            pezzi .append ("{\\c"+colore_tag (colore )+"}"+testo_ass (token ,maiuscolo )+ripristina )
        else :
            pezzi .append (testo_ass (token ,maiuscolo ))
    return "".join (pezzi )
def testo_glow (testo ,maiuscolo ,colori ,colore_base ):
    pezzi ,k =[],0
    for token in re .split (r"(\s+)",testo ):
        if not token :
            continue
        if token .isspace ():
            pezzi .append (testo_ass (token ,maiuscolo ))
            continue
        colore =colori [k ]if k <len (colori )else None
        k +=1
        t =colore_tag (colore or colore_base )
        pezzi .append ("{\\1c"+t +"\\3c"+t +"}"+testo_ass (token ,maiuscolo ))
    return "".join (pezzi )
def testo_ass (testo ,maiuscolo ):
    testo =testo .replace ("{","(").replace ("}",")").replace ("\\","/").replace ("\n","\\N")
    return testo .upper ()if maiuscolo else testo
def tempi_parole_blocco (segmenti ,blocco ,n_parole ):
    if not segmenti :
        return None
    trovate =[(w [0 ],w [1 ])for s in segmenti for w in s ["parole"]
    if w [0 ]>=blocco [0 ]-0.05 and w [1 ]<=blocco [1 ]+0.05 ]
    return trovate if len (trovate )==n_parole else None
def tempi_blocco (segmenti ,blocco ):
    parole =blocco [2 ].split ()
    if not parole :
        return []
    reali =tempi_parole_blocco (segmenti ,blocco ,len (parole ))
    if reali is not None :
        return reali
    totale =sum (len (w )for w in parole )or 1
    durata =blocco [1 ]-blocco [0 ]
    tempi ,t0 =[],blocco [0 ]
    for w in parole :
        t1 =t0 +durata *len (w )/totale
        tempi .append ((t0 ,t1 ))
        t0 =t1
    return tempi
def onda_lettera (n ,totale ,durata ):
    inizio =durata *0.6 *n /max (1 ,totale -1 )
    return round (inizio ),round (inizio +durata *0.25 ),round (inizio +durata *0.4 )
def onda_ass (corpo ,durata ):
    pezzi =re .split (r"(\{[^}]*\}|\\[Nnh]| )",corpo )
    def lettere (p ):
        return bool (p )and p !=" "and p [0 ]not in "{\\"
    totale =sum (len (p )for p in pezzi if lettere (p ))
    n ,uscita =0 ,[]
    for p in pezzi :
        if not lettere (p ):
            uscita .append (p )
            continue
        for c in p :
            a ,b ,f =onda_lettera (n ,totale ,durata )
            uscita .append (f"{{\\1a&HFF&\\3a&HFF&\\4a&HFF&\\fscy40"
            f"\\t({a },{b },\\1a&H00&\\3a&H00&\\4a&H64&\\fscy135)"
            f"\\t({b },{f },\\fscy100)}}{c }")
            n +=1
    return "".join (uscita )
def genera_ass (blocchi ,segmenti ,stile ):
    larghezza ,altezza =RISOLUZIONI [stile ["risoluzione"]]
    dimensione =max (8 ,round (altezza *stile ["dimensione"]/100 ))
    contorno =round (dimensione *stile ["spessore"]/100 )
    ombra =round (dimensione *stile ["ombra"]/100 )
    margine_v =round (altezza *stile ["margine"]/100 )
    margine_l =round (larghezza *0.06 )
    pos_x =round (larghezza *float (stile .get ("pos_x",50 ))/100 )
    pos_y =round (altezza *float (stile .get ("pos_y",86 ))/100 )
    allineamento ={"sinistra":4 ,"centro":5 ,"destra":6 }.get (
    stile .get ("allineamento","centro"),5 )
    animazione =stile .get ("animazione","nessuna")
    durata_anim =max (80 ,min (1500 ,int (stile .get ("durata_animazione",240 ))))
    una_parola =bool (stile .get ("una_parola"))
    if una_parola :
        stile =dict (stile ,karaoke =False )
    box_parola =bool (stile .get ("riquadro_parola"))and bool (stile .get ("karaoke"))and not stile .get ("sfondo")
    rotazione =float (stile .get ("rotazione",0 )or 0 )
    rot =f"\\org({pos_x },{pos_y })\\frz{rotazione :g}"if rotazione else ""
    pos_fissa =f"\\pos({pos_x },{pos_y }){rot }"
    alfa_glow_n =0
    def dissolvi (modo ,kf ):
        if modo =="box":
            bersagli =[("3a",alfa_box_n )]
        elif modo =="testo":
            bersagli =[("1a",0 )]
        elif modo =="glow":
            bersagli =[("1a",alfa_glow_n ),("3a",alfa_glow_n )]
        elif scatola :
            bersagli =[("1a",0 ),("3a",alfa_box_n )]
        else :
            bersagli =[("alpha",0 )]
        def valori (v ):
            return "".join (f"\\{t }&H{round (255 -v *(255 -b )):02X}&"for t ,b in bersagli )
        out =valori (kf [0 ][1 ])
        for (f0 ,_ ),(f1 ,v1 )in zip (kf ,kf [1 :]):
            out +=f"\\t({round (f0 *durata_anim )},{round (f1 *durata_anim )},{valori (v1 )})"
        return out
    def tag_animazione (modo ="pieno",alfa =None ):
        if modo =="evento"and animazione =="fade":
            return f"\\fad({durata_anim },0)"
        if animazione in ("slam","scorri","sfarfallio"):
            scala =(f"\\fscx165\\fscy165\\t(0,{durata_anim },0.5,\\fscx100\\fscy100)"
            if animazione =="slam"else "")
            if modo =="evento":
                return scala +f"\\fad({durata_anim },0)"
            kf ={"slam":[(0.0 ,0.0 ),(0.45 ,1.0 )],"scorri":[(0.0 ,0.0 ),(1.0 ,1.0 )],
            "sfarfallio":SFARFALLIO }[animazione ]
            return scala +dissolvi (modo ,kf )
        if animazione =="pop":
            return (f"\\fscx65\\fscy65\\t(0,{durata_anim },"
            f"\\fscx100\\fscy100)")
        if animazione =="fade":
            if modo =="box":
                return f"\\3a&HFF&\\t(0,{durata_anim },\\3a&H{alfa_box }&)"
            if modo =="testo":
                return f"\\1a&HFF&\\t(0,{durata_anim },\\1a&H00&)"
            if modo =="glow":
                return f"\\alpha&HFF&\\t(0,{durata_anim },\\1a&H{alfa }&\\3a&H{alfa }&)"
            if scatola :
                return (f"\\1a&HFF&\\3a&HFF&\\t(0,{durata_anim },"
                f"\\1a&H00&\\3a&H{alfa_box }&)")
            return f"\\alpha&HFF&\\t(0,{durata_anim },\\alpha&H00&)"
        if animazione =="salita":
            return ""
        if animazione =="rimbalzo":
            meta =max (1 ,durata_anim //2 )
            return (f"\\fscx70\\fscy70\\t(0,{meta },\\fscx115\\fscy115)"
            f"\\t({meta },{durata_anim },\\fscx100\\fscy100)")
        return ""
    base =colore_ass (stile ["colore"])
    scatola =bool (stile .get ("sfondo"))
    if scatola :
        contorno =round (dimensione *0.22 )
        ombra =0
        colore_contorno =colore_ass_alpha (stile .get ("col_sfondo","#000000"),
        stile .get ("opacita_sfondo",70 ))
    else :
        colore_contorno =colore_ass (stile ["contorno"])
    alfa_box =f"{round (255 *(100 -max (0 ,min (100 ,int (stile .get ('opacita_sfondo',70 )))))/100 ):02X}"
    alfa_box_n =int (alfa_box ,16 )
    glow =bool (stile .get ("glow"))and not scatola
    glow_testo =glow and bool (stile .get ("glow_come_testo"))
    strati_glow =[]
    if glow :
        forza =max (0 ,min (100 ,int (stile .get ("intensita_glow",50 ))))
        extra =max (2 ,round (dimensione *(0.08 +0.30 *forza /100 )))
        col_glow =colore_tag (stile .get ("col_glow","#FFFFFF"))
        strati_glow =[(contorno +extra ,max (1 ,round (extra *1.1 ))),
        (contorno +round (extra *0.45 ),max (1 ,round (extra *0.5 )))]
        opacita_g =max (0 ,min (100 ,int (stile .get ("opacita_glow",100 ))))
        alfa_glow =f"{round (255 *(100 -opacita_g )/100 ):02X}"
        alfa_glow_n =int (alfa_glow ,16 )
    righe =[
    "[Script Info]","ScriptType: v4.00+",
    f"PlayResX: {larghezza }",f"PlayResY: {altezza }",
    "WrapStyle: 0","ScaledBorderAndShadow: yes","",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
    "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
    "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    f"Style: Default,{stile ['font']},{dimensione },{base },{base },"
    f"{colore_contorno },&H64000000,{-1 if stile ['grassetto']else 0 },"
    f"{-1 if stile .get ('corsivo')else 0 },0,0,100,100,0,0,{3 if scatola else 1 },"
    f"{contorno },{ombra },5,{margine_l },{margine_l },"
    f"{margine_v },1",
    "","[Events]",
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    maius =stile ["maiuscolo"]
    if una_parola :
        eventi =[]
        for b in blocchi :
            parole_b =b [2 ].split ()
            if not parole_b :
                continue
            tempi_b =tempi_blocco (segmenti ,b )
            colori_b =colori_parole (parole_b ,stile )
            for k ,w in enumerate (parole_b ):
                ini =b [0 ]if k ==0 else tempi_b [k ][0 ]
                fin =(b [1 ]if k ==len (parole_b )-1
                else min (tempi_b [k +1 ][0 ],tempi_b [k ][1 ]+0.30 ))
                eventi .append ((ini ,max (fin ,ini +0.05 ),w ,[colori_b [k ]]))
    else :
        eventi =[(b [0 ],b [1 ],b [2 ],None )for b in blocchi ]
    for b in eventi :
        inizio ,fine ,testo =b [0 ],b [1 ],b [2 ]
        if not testo .strip ():
            continue
        if animazione =="salita":
            posizione_tag =f"\\move({pos_x },{pos_y +round (altezza *.055 )},{pos_x },{pos_y },0,{durata_anim })"
        elif animazione =="scorri":
            posizione_tag =(f"\\move({pos_x -round (larghezza *.10 )},{pos_y },{pos_x },{pos_y },"
            f"0,{durata_anim })")
        else :
            posizione_tag =f"\\pos({pos_x },{pos_y })"
        posizione_tag +=rot
        prefisso ="{\\an"+str (allineamento )+posizione_tag +tag_animazione ()+"}"
        prefisso_fisso ="{\\an"+str (allineamento )+pos_fissa +"}"
        colori =b [3 ]if b [3 ]is not None else colori_parole (testo .split (),stile )
        due_livelli =scatola and (stile ["karaoke"]or any (colori ))
        livello =1 if (due_livelli or glow or box_parola )else 0
        if glow :
            parole_g =testo .split ()
            if glow_testo and stile ["karaoke"]:
                tempi_g =tempi_blocco (segmenti ,b )
                passi_g =[(inizio if k ==0 else tempi_g [k ][0 ],
                fine if k ==len (parole_g )-1 else tempi_g [k +1 ][0 ],k )
                for k in range (len (parole_g ))]
            else :
                passi_g =[(inizio ,fine ,None )]
            for n ,(start_g ,end_g ,k_g )in enumerate (passi_g ):
                for bordo_g ,sfoca_g in strati_glow :
                    movimento =((posizione_tag +tag_animazione ("glow",alfa_glow ))if n ==0
                    else pos_fissa )
                    if glow_testo :
                        colori_g =[stile ["evidenzia"]if j ==k_g else colori [j ]for j in range (len (parole_g ))]
                        corpo_g =testo_glow (" ".join (parole_g )if stile ["karaoke"]else testo ,
                        maius ,colori_g ,stile ["colore"])
                        tag_col =""
                    else :
                        corpo_g =testo_ass (" ".join (parole_g )if stile ["karaoke"]else testo ,maius )
                        tag_col =f"\\1c{col_glow }\\3c{col_glow }"
                    tag_g =("{\\an"+str (allineamento )+f"\\1a&H{alfa_glow }&\\3a&H{alfa_glow }&"
                    +movimento +f"\\bord{bordo_g }\\blur{sfoca_g }\\shad0"+tag_col +"}")
                    righe .append (f"Dialogue: 0,{tempo_ass (start_g )},{tempo_ass (end_g )},Default,,0,0,0,,"
                    f"{tag_g }{corpo_g }")
        if due_livelli :
            base_tag ="{\\an"+str (allineamento )
            senza_box ="\\bord0\\shad0\\3a&HFF&"
            prefisso =base_tag +posizione_tag +tag_animazione ("testo")+senza_box +"}"
            prefisso_fisso ="{\\an"+str (allineamento )+pos_fissa +senza_box +"}"
            testo_box =(" ".join (testo_ass (w ,maius )for w in testo .split ())if stile ["karaoke"]
            else testo_ass (testo ,maius ))
            tag_box =("{\\an"+str (allineamento )+posizione_tag +tag_animazione ("box")
            +"\\1a&HFF&\\shad0}")
            righe .append (f"Dialogue: 0,{tempo_ass (inizio )},{tempo_ass (fine )},Default,,0,0,0,,"
            f"{tag_box }{testo_box }")
        if not stile ["karaoke"]:
            corpo =(testo_colorato (testo ,maius ,colori ,stile ["colore"])if any (colori )
            else testo_ass (testo ,maius ))
            if animazione =="onda":
                corpo =onda_ass (corpo ,durata_anim )
            righe .append (f"Dialogue: {livello },{tempo_ass (inizio )},{tempo_ass (fine )},Default,,0,0,0,,"
            f"{prefisso }{corpo }")
            continue
        parole =testo .split ()
        tempi =tempi_blocco (segmenti ,b )
        evidenzia ="{\\c"+colore_tag (stile ["evidenzia"])+"}"
        normale ="{\\c"+colore_tag (stile ["colore"])+"}"
        for k in range (len (parole )):
            start =inizio if k ==0 else tempi [k ][0 ]
            end =fine if k ==len (parole )-1 else tempi [k +1 ][0 ]
            if box_parola :
                pezzi_b =[("{\\3a&H00&}"+testo_ass (w ,maius )+"{\\3a&HFF&}")if j ==k
                else testo_ass (w ,maius )for j ,w in enumerate (parole )]
                pre_b =("{\\an"+str (allineamento )
                +((posizione_tag +tag_animazione ("evento"))if k ==0 else pos_fissa )
                +f"\\1a&HFF&\\3a&HFF&\\shad0\\bord{round (dimensione *0.26 )}"
                +"\\3c"+colore_tag (stile .get ("col_riquadro_parola","#7C3AED"))+"}")
                righe .append (f"Dialogue: 0,{tempo_ass (start )},{tempo_ass (end )},Default,,0,0,0,,"
                f"{pre_b }{' '.join (pezzi_b )}")
            pezzi =[(evidenzia +testo_ass (w ,maius )+normale )if j ==k
            else (("{\\c"+colore_tag (colori [j ])+"}"+testo_ass (w ,maius )+normale )
            if colori [j ]else testo_ass (w ,maius ))
            for j ,w in enumerate (parole )]
            corpo =" ".join (pezzi )
            if animazione =="onda"and k ==0 :
                corpo =onda_ass (corpo ,durata_anim )
            righe .append (f"Dialogue: {livello },{tempo_ass (start )},{tempo_ass (end )},Default,,0,0,0,,"
            f"{prefisso if k ==0 else prefisso_fisso }{corpo }")
    return "\n".join (righe )+"\n"
def trova_ffmpeg ():
    percorso =shutil .which ("ffmpeg")
    if not percorso :
        raise RuntimeError ("FFmpeg non trovato. Installalo con:  winget install ffmpeg")
    return percorso
def durata_media (percorso ):
    ffprobe =shutil .which ("ffprobe")
    if not ffprobe :
        return None
    try :
        r =subprocess .run (
        [ffprobe ,"-v","error","-show_entries","format=duration",
        "-of","default=nw=1:nk=1",str (percorso )],
        capture_output =True ,text =True ,creationflags =NO_WINDOW )
        return float (r .stdout .strip ())
    except Exception :
        return None
def parse_silenzi (testo ,durata =None ):
    silenzi ,inizio =[],None
    for riga in testo .splitlines ():
        m =re .search (r"silence_start: (-?[\d.]+)",riga )
        if m :
            inizio =max (0.0 ,float (m .group (1 )))
            continue
        m =re .search (r"silence_end: ([\d.]+)",riga )
        if m and inizio is not None :
            silenzi .append ((inizio ,float (m .group (1 ))))
            inizio =None
    if inizio is not None and durata :
        silenzi .append ((inizio ,durata ))
    return silenzi
def complementare (intervalli ,durata ):
    risultato ,cursore =[],0.0
    for a ,b in intervalli :
        if a -cursore >0.01 :
            risultato .append ((cursore ,a ))
        cursore =max (cursore ,b )
    if durata and durata -cursore >0.01 :
        risultato .append ((cursore ,durata ))
    return risultato
def rileva_silenzi (video ,soglia_db ,durata_min ,cosa ,messaggio ,progresso =None ):
    ffmpeg =trova_ffmpeg ()
    messaggio ("Cerco i silenzi...")
    r =subprocess .run (
    [ffmpeg ,"-hide_banner","-nostats","-i",str (video ),"-vn",
    "-af",f"silencedetect=noise={soglia_db }dB:d={durata_min }","-f","null","-"],
    capture_output =True ,text =True ,creationflags =NO_WINDOW )
    if r .returncode !=0 :
        ultime =r .stderr .strip ().splitlines ()
        raise RuntimeError (ultime [-1 ]if ultime else "FFmpeg non e' riuscito")
    durata =durata_media (video )
    silenzi =parse_silenzi (r .stderr ,durata )
    return silenzi if cosa =="silenzi"else complementare (silenzi ,durata )
def scrivi_csv_intervalli (intervalli ,percorso ):
    with open (percorso ,"w",encoding ="utf-8",newline ="")as f :
        scrittore =csv .writer (f )
        scrittore .writerow (["n","inizio_s","fine_s","durata_s","inizio_tc","fine_tc"])
        for n ,(a ,b )in enumerate (intervalli ,1 ):
            scrittore .writerow ([n ,f"{a :.3f}",f"{b :.3f}",f"{b -a :.3f}",
            formatta_tempo (a ).replace (",","."),
            formatta_tempo (b ).replace (",",".")])
def brucia_sottotitoli (video ,contenuto_ass ,destinazione ,messaggio ,progresso ,opzioni =None ):
    o =dict (encoder =IMP_AVANZATE_BASE ["encoder"],crf =IMP_AVANZATE_BASE ["crf"],
    preset =IMP_AVANZATE_BASE ["preset_video"])
    o .update (opzioni or {})
    ffmpeg =trova_ffmpeg ()
    durata =durata_media (video )
    def video_args (encoder ):
        if encoder =="nvenc":
            return ["-c:v","h264_nvenc","-rc","vbr","-cq",str (o ["crf"]),"-b:v","0",
            "-pix_fmt","yuv420p"]
        return ["-c:v","libx264","-crf",str (o ["crf"]),"-preset",str (o ["preset"]),
        "-pix_fmt","yuv420p"]
    with tempfile .TemporaryDirectory ()as cartella :
        with open (Path (cartella )/"sub.ass","w",encoding ="utf-8")as f :
            f .write (contenuto_ass )
        def esegui (encoder ):
            comando =[ffmpeg ,"-y","-hide_banner","-loglevel","error",
            "-progress","pipe:1","-nostats","-i",str (video ),
            "-vf","ass=sub.ass"]+video_args (encoder )+["-c:a","aac","-b:a","192k",str (destinazione )]
            proc =subprocess .Popen (comando ,cwd =cartella ,stdout =subprocess .PIPE ,
            stderr =subprocess .STDOUT ,text =True ,
            creationflags =NO_WINDOW )
            _PROCESSI .add (proc )
            errori =[]
            for riga in proc .stdout :
                riga =riga .strip ()
                m =re .match (r"out_time_(?:us|ms)=(\d+)",riga )
                if m and durata :
                    progresso (min (99 ,int (int (m .group (1 ))/1e6 /durata *100 )))
                elif "="not in riga and riga :
                    errori .append (riga )
            proc .wait ()
            _PROCESSI .discard (proc )
            if _IN_CHIUSURA :
                Path (destinazione ).unlink (missing_ok =True )
                raise RuntimeError ("Operazione interrotta")
            return proc .returncode ,errori
        messaggio ("Creo il video con i sottotitoli...")
        codice ,errori =esegui (o ["encoder"])
        if codice !=0 and o ["encoder"]=="nvenc":
            messaggio ("Codifica su GPU non disponibile: riprovo sulla CPU (piu' lento).")
            progresso (0 )
            codice ,errori =esegui ("cpu")
        if codice !=0 :
            raise RuntimeError (" ".join (errori [-3 :])or "FFmpeg non e' riuscito")
    progresso (100 )
    return str (destinazione )
def calcola_picchi (video ,campioni_al_secondo =100 ):
    import array
    ffmpeg =trova_ffmpeg ()
    r =subprocess .run ([ffmpeg ,"-v","error","-i",str (video ),"-vn","-ac","1",
    "-ar","8000","-f","s16le","-"],
    capture_output =True ,creationflags =NO_WINDOW )
    if r .returncode !=0 or len (r .stdout )<2 :
        return []
    passo =max (1 ,8000 //campioni_al_secondo )
    try :
        import numpy as np
        dati =np .frombuffer (r .stdout [:len (r .stdout )//2 *2 ],dtype ="<i2").astype (np .int32 )
        dati =np .abs (dati )
        resto =len (dati )%passo
        if resto :
            dati =np .concatenate ([dati ,np .zeros (passo -resto ,dtype =np .int32 )])
        picchi =dati .reshape (-1 ,passo ).max (axis =1 ).tolist ()
    except ImportError :
        dati =array .array ("h")
        dati .frombytes (r .stdout [:len (r .stdout )//2 *2 ])
        if sys .byteorder =="big":
            dati .byteswap ()
        picchi =[max (map (abs ,dati [i :i +passo ]))for i in range (0 ,len (dati ),passo )]
    massimo =max (picchi )or 1
    return [(p /massimo )**0.5 for p in picchi ]
def costruisci_livelli (picchi ):
    if not picchi :
        return []
    livelli =[picchi ]
    while len (livelli [-1 ])>32 :
        prec =livelli [-1 ]
        livelli .append ([max (prec [i :i +2 ])for i in range (0 ,len (prec ),2 )])
    return livelli
def valore_picco (livelli ,t0 ,t1 ,campioni_al_secondo =25 ):
    if not livelli :
        return 0.0
    larghezza =max (1.0 ,(t1 -t0 )*campioni_al_secondo )
    livello =min (len (livelli )-1 ,int (math .log2 (larghezza )))
    durata_cella =(2 **livello )/campioni_al_secondo
    i0 =max (0 ,int (t0 /durata_cella ))
    i1 =max (i0 +1 ,int (math .ceil (t1 /durata_cella )))
    parte =livelli [livello ][i0 :i1 ]
    return max (parte )if parte else 0.0
def estrai_miniature (video ,durata ,altezza =96 ):
    ffmpeg =trova_ffmpeg ()
    cartella =tempfile .mkdtemp (prefix ="sottotitoli_tl_")
    passo =max (1.0 ,durata /40 )if durata else 1.0
    comando =[ffmpeg ,"-v","error","-y"]
    if durata >180 :
        comando +=["-skip_frame","nokey"]
    comando +=["-i",str (video ),"-an","-vf",f"fps=1/{passo :.3f},scale=-2:{altezza }",
    "-q:v","5",os .path .join (cartella ,"m_%04d.jpg")]
    subprocess .run (comando ,capture_output =True ,creationflags =NO_WINDOW )
    file =sorted (f for f in os .listdir (cartella )if f .endswith (".jpg"))
    return cartella ,[(i *passo ,os .path .join (cartella ,f ))for i ,f in enumerate (file )]
def formatta_tc (secondi ,decimali =1 ):
    unita =10 **decimali
    totale_unita =int (round (max (0.0 ,secondi )*unita ))
    totale ,frazione =divmod (totale_unita ,unita )
    ore ,resto =divmod (totale ,3600 )
    minuti ,sec =divmod (resto ,60 )
    base =f"{ore }:{minuti :02}:{sec :02}"if ore else f"{minuti }:{sec :02}"
    return f"{base }.{frazione :0{decimali }}"if decimali else base
def isola_voce (video ,cartella ,usa_gpu ,messaggio ):
    import importlib .util
    if importlib .util .find_spec ("demucs")is None :
        raise ModuleNotFoundError ("demucs",name ="demucs")
    def esegui (dispositivo ):
        comando =[sys .executable ,"-m","demucs","--two-stems=vocals","-n","htdemucs",
        "-d",dispositivo ,"-o",str (cartella ),str (video )]
        proc =subprocess .Popen (comando ,stdout =subprocess .PIPE ,stderr =subprocess .STDOUT ,
        text =True ,creationflags =NO_WINDOW )
        _PROCESSI .add (proc )
        ultima ,ultimo_invio ="",0.0
        for riga in proc .stdout :
            ultima =riga .strip ()or ultima
            if time .time ()-ultimo_invio >3 :
                messaggio (f"Voce: {ultima [-70 :]}")
                ultimo_invio =time .time ()
        proc .wait ()
        _PROCESSI .discard (proc )
        if _IN_CHIUSURA :
            raise RuntimeError ("Operazione interrotta")
        return proc .returncode ,ultima
    codice ,ultima =esegui ("cuda"if usa_gpu else "cpu")
    if codice !=0 and usa_gpu :
        messaggio ("Demucs su GPU non riuscito, riprovo sulla CPU...")
        codice ,ultima =esegui ("cpu")
    if codice !=0 :
        raise RuntimeError (f"Demucs non e' riuscito: {ultima [-120 :]}")
    voce =Path (cartella )/"htdemucs"/Path (video ).stem /"vocals.wav"
    if not voce .exists ():
        raise RuntimeError ("Demucs non ha prodotto il file con la voce.")
    return str (voce )
def crea_palette (c ):
    p =QPalette ()
    ruoli =QPalette .ColorRole
    p .setColor (ruoli .Window ,QColor (c ["sfondo"]))
    p .setColor (ruoli .WindowText ,QColor (c ["testo"]))
    p .setColor (ruoli .Base ,QColor (c ["base"]))
    p .setColor (ruoli .AlternateBase ,QColor (c ["alt"]))
    p .setColor (ruoli .Text ,QColor (c ["testo"]))
    p .setColor (ruoli .Button ,QColor (c ["card"]))
    p .setColor (ruoli .ButtonText ,QColor (c ["testo"]))
    p .setColor (ruoli .ToolTipBase ,QColor (c ["card"]))
    p .setColor (ruoli .ToolTipText ,QColor (c ["testo"]))
    p .setColor (ruoli .PlaceholderText ,QColor (c ["tenue"]))
    p .setColor (ruoli .Highlight ,QColor (c ["accento"]))
    p .setColor (ruoli .HighlightedText ,QColor ("#ffffff"))
    disattivo =QPalette .ColorGroup .Disabled
    for ruolo in (ruoli .Text ,ruoli .ButtonText ,ruoli .WindowText ):
        p .setColor (disattivo ,ruolo ,QColor (c ["tenue"]))
    return p
_CARTELLA_ICONE =None
def crea_icone_frecce (colore ):
    global _CARTELLA_ICONE
    if _CARTELLA_ICONE is None :
        _CARTELLA_ICONE =tempfile .mkdtemp (prefix ="sottotitoli_ui_")
    percorsi ={}
    for nome ,verso in (("giu",1 ),("su",-1 )):
        pm =QPixmap (24 ,24 )
        pm .fill (Qt .GlobalColor .transparent )
        p =QPainter (pm )
        p .setRenderHint (QPainter .RenderHint .Antialiasing )
        p .setPen (QPen (QColor (colore ),2.4 ,Qt .PenStyle .SolidLine ,Qt .PenCapStyle .RoundCap ,
        Qt .PenJoinStyle .RoundJoin ))
        y =9 if verso ==1 else 15
        p .drawPolyline (QPolygonF ([QPointF (6 ,y ),QPointF (12 ,y +6 *verso ),QPointF (18 ,y )]))
        p .end ()
        file =os .path .join (_CARTELLA_ICONE ,f"{nome }_{colore .lstrip ('#')}.png")
        pm .save (file )
        percorsi [nome ]=file .replace ("\\","/")
    return percorsi
def crea_stylesheet (c ):
    ic =crea_icone_frecce (c ["tenue"])
    return f"""
    QWidget#radice {{ background: {c ['sfondo']}; }}
    QFrame#card {{ background: {c ['card']}; border: 1px solid {c ['bordo']}; border-radius: 12px; }}
    QLabel {{ background: transparent; }}
    QLabel#titoloCard {{ font-weight: 600; font-size: 14px; }}
    QLabel#tenue {{ color: {c ['tenue']}; }}
    QLabel#zonaDrop {{ border: 2px dashed {c ['bordo']}; border-radius: 10px; color: {c ['tenue']}; padding: 16px; }}
    QLabel#stato[errore="true"] {{ color: {c ['errore']}; }}
    QPushButton {{ background: {c ['card']}; border: 1px solid {c ['bordo']}; border-radius: 8px; padding: 7px 14px; }}
    QPushButton:hover {{ border-color: {c ['accento']}; }}
    QPushButton:disabled {{ color: {c ['tenue']}; }}
    QPushButton:checked {{ background: {c ['accento']}; color: #ffffff; border-color: {c ['accento']}; }}
    QPushButton#primario {{ background: {c ['accento']}; color: #ffffff; border: none; padding: 12px; font-weight: 600; font-size: 14px; }}
    QPushButton#primario:disabled {{ background: {c ['bordo']}; color: {c ['tenue']}; }}
    QPushButton::menu-indicator {{ subcontrol-position: right center; right: 8px; }}
    QProgressBar {{ border: none; border-radius: 4px; background: {c ['bordo']}; }}
    QProgressBar::chunk {{ background: {c ['accento']}; border-radius: 4px; }}
    QTableWidget {{ background: {c ['base']}; alternate-background-color: {c ['alt']};
                    border: 1px solid {c ['bordo']}; border-radius: 8px; gridline-color: {c ['bordo']}; }}
    QHeaderView::section {{ background: {c ['alt']}; color: {c ['tenue']}; border: none; padding: 8px 10px;
                            font-weight: 600; }}
    QTableWidget::item {{ padding: 4px 8px; }}
    QTextEdit, QListWidget {{ background: {c ['base']}; border: 1px solid {c ['bordo']}; border-radius: 8px; }}
    QToolButton#sezione {{ border: none; font-weight: 600; background: transparent; }}
    QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox {{
        background: {c ['base']}; border: 1px solid {c ['bordo']}; border-radius: 8px;
        padding: 5px 8px; min-height: 18px; selection-background-color: {c ['accento']}; }}
    QComboBox:hover, QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover {{ border-color: {c ['tenue']}; }}
    QComboBox:focus, QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {c ['accento']}; }}
    QComboBox:disabled, QLineEdit:disabled, QSpinBox:disabled {{ color: {c ['tenue']}; }}
    QComboBox::drop-down {{ border: none; width: 26px; }}
    QComboBox::down-arrow {{ image: url({ic ['giu']}); width: 12px; height: 12px; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border;
        subcontrol-position: top right; width: 22px; border: none; }}
    QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border;
        subcontrol-position: bottom right; width: 22px; border: none; }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url({ic ['su']}); width: 10px; height: 10px; }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url({ic ['giu']}); width: 10px; height: 10px; }}
    QComboBox QAbstractItemView {{ background: {c ['base']}; border: 1px solid {c ['bordo']};
        selection-background-color: {c ['accento']}; selection-color: #ffffff; outline: none; padding: 4px; }}
    QMenu {{ background: {c ['card']}; border: 1px solid {c ['bordo']}; border-radius: 8px; padding: 6px; }}
    QMenu::item {{ padding: 7px 22px; border-radius: 6px; }}
    QMenu::item:selected {{ background: {c ['accento']}; color: #ffffff; }}
    QMenu::separator {{ height: 1px; background: {c ['bordo']}; margin: 5px 8px; }}
    QToolTip {{ background: {c ['card']}; color: {c ['testo']}; border: 1px solid {c ['bordo']}; padding: 5px; }}
    QCheckBox {{ spacing: 8px; }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {c ['bordo']}; border-radius: 4px; min-height: 36px; }}
    QScrollBar::handle:horizontal {{ background: {c ['bordo']}; border-radius: 4px; min-width: 36px; }}
    QScrollBar::handle:hover {{ background: {c ['tenue']}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    QSplitter::handle {{ background: transparent; }}
    QSlider::groove:horizontal {{ height: 4px; background: {c ['bordo']}; border-radius: 2px; }}
    QSlider::sub-page:horizontal {{ background: {c ['accento']}; border-radius: 2px; }}
    QSlider::handle:horizontal {{ background: {c ['accento']}; width: 14px; height: 14px;
        margin: -5px 0; border-radius: 7px; }}
    QLabel#tempoTl {{ font-family: Consolas, "SF Mono", Menlo, monospace; font-size: 15px; font-weight: 600; }}
    QTabWidget::pane {{ border: none; }}
    QTabWidget::tab-bar {{ left: 16px; }}
    QTabBar::tab {{ background: transparent; color: {c ['tenue']}; padding: 10px 20px 8px 20px;
                    margin-right: 6px; border: none; border-bottom: 3px solid transparent;
                    font-weight: 600; font-size: 14px; }}
    QTabBar::tab:selected {{ color: {c ['testo']}; border-bottom: 3px solid {c ['accento']}; }}
    QTabBar::tab:hover {{ color: {c ['testo']}; }}
    """
def crea_card (titolo =None ):
    riquadro =QFrame ()
    riquadro .setObjectName ("card")
    layout =QVBoxLayout (riquadro )
    layout .setContentsMargins (16 ,14 ,16 ,16 )
    layout .setSpacing (10 )
    if titolo :
        etichetta =QLabel (titolo )
        etichetta .setObjectName ("titoloCard")
        layout .addWidget (etichetta )
    return riquadro ,layout
class Sezione (QWidget ):
    def __init__ (self ,titolo ,contenuto ):
        super ().__init__ ()
        layout =QVBoxLayout (self )
        layout .setContentsMargins (0 ,0 ,0 ,0 )
        self .bottone =QToolButton ()
        self .bottone .setObjectName ("sezione")
        self .bottone .setText (" "+titolo )
        self .bottone .setCheckable (True )
        self .bottone .setToolButtonStyle (Qt .ToolButtonStyle .ToolButtonTextBesideIcon )
        self .bottone .setArrowType (Qt .ArrowType .RightArrow )
        self .bottone .toggled .connect (self .alterna )
        self .contenuto =contenuto
        self .contenuto .setVisible (False )
        layout .addWidget (self .bottone )
        layout .addWidget (self .contenuto )
    def alterna (self ,aperta ):
        freccia =Qt .ArrowType .DownArrow if aperta else Qt .ArrowType .RightArrow
        self .bottone .setArrowType (freccia )
        self .contenuto .setVisible (aperta )
class PaginaColonne (QWidget ):
    LARGHEZZA_MIN ,LARGHEZZA_MAX ,COLONNE_MAX =430 ,640 ,3
    def __init__ (self ):
        super ().__init__ ()
        self .riquadri =[]
        self .n =0
        esterno =QHBoxLayout (self )
        esterno .setContentsMargins (16 ,16 ,16 ,16 )
        esterno .setSpacing (12 )
        self .colonne =[]
        for _ in range (self .COLONNE_MAX ):
            contenitore =QWidget ()
            contenitore .setMaximumWidth (self .LARGHEZZA_MAX )
            colonna =QVBoxLayout (contenitore )
            colonna .setContentsMargins (0 ,0 ,0 ,0 )
            colonna .setSpacing (12 )
            colonna .addStretch (1 )
            esterno .addWidget (contenitore ,100 )
            self .colonne .append (colonna )
        esterno .addStretch (1 )
    def addWidget (self ,riquadro ):
        riquadro .setSizePolicy (QSizePolicy .Policy .Preferred ,QSizePolicy .Policy .Fixed )
        self .riquadri .append (riquadro )
    def disponi (self ,n ):
        if n ==self .n :
            return
        self .n =n
        for riquadro in self .riquadri :
            for colonna in self .colonne :
                colonna .removeWidget (riquadro )
        altezze =[0 ]*n
        for riquadro in self .riquadri :
            i =altezze .index (min (altezze ))
            colonna =self .colonne [i ]
            colonna .insertWidget (colonna .count ()-1 ,riquadro )
            altezze [i ]+=riquadro .sizeHint ().height ()+12
        for i ,colonna in enumerate (self .colonne ):
            colonna .parentWidget ().setVisible (i <n )
    def resizeEvent (self ,evento ):
        self .disponi (max (1 ,min (self .COLONNE_MAX ,self .width ()//self .LARGHEZZA_MIN )))
        super ().resizeEvent (evento )
    def minimumSizeHint (self ):
        return QSize (self .LARGHEZZA_MIN ,super ().minimumSizeHint ().height ())
class Trascrittore (QThread ):
    messaggio =Signal (str )
    progresso =Signal (int )
    finito =Signal (object )
    errore =Signal (str )
    def __init__ (self ,video ,imp ):
        super ().__init__ ()
        self .video =video
        self .imp =imp
    def run (self ):
        imp =self .imp
        cartella_tmp =None
        try :
            self .messaggio .emit (f"--- {Path (self .video ).name } ---")
            file_audio =self .video
            if imp ["isola_voce"]:
                cartella_tmp =tempfile .mkdtemp (prefix ="sottotitoli_")
                self .messaggio .emit ("Isolo la voce con Demucs (puo' richiedere un po')...")
                self .progresso .emit (-1 )
                file_audio =isola_voce (self .video ,cartella_tmp ,imp ["gpu"],self .messaggio .emit )
            self .messaggio .emit ("Carico il modello (la prima volta lo scarica)...")
            try :
                segmenti ,rilevata =trascrivi (
                file_audio ,imp ,self .messaggio .emit ,self .progresso .emit )
            except Exception as e :
                if not (imp ["gpu"]and errore_gpu (e )):
                    raise
                self .messaggio .emit ("GPU non utilizzabile, riprovo sulla CPU (piu' lento).")
                imp =dict (imp ,gpu =False )
                segmenti ,rilevata =trascrivi (
                file_audio ,imp ,self .messaggio .emit ,self .progresso .emit )
            rif_inizio =imp .get ("rifinisci_inizio",True )
            rif_fine =imp .get ("rifinisci_fine",True )
            if rif_inizio or rif_fine :
                try :
                    self .messaggio .emit ("Rifinisco inizio e fine dei sottotitoli con la voce...")
                    silenzi =rileva_silenzi (file_audio ,imp .get ("soglia_silenzio_db",-40 ),0.15 ,
                    "silenzi",lambda *_ :None )
                    if rif_inizio :
                        n =rifinisci_inizi (segmenti ,silenzi ,imp .get ("margine_voce_ms",80 )/1000.0 )
                        self .messaggio .emit (f"Inizio corretto in {n } punti."if n
                        else "Nessun inizio da correggere.")
                    if rif_fine :
                        n =rifinisci_fini (segmenti ,silenzi ,imp .get ("margine_fine_ms",120 )/1000.0 )
                        self .messaggio .emit (f"Fine corretta in {n } punti."if n
                        else "Nessuna fine da correggere.")
                except Exception as e :
                    self .messaggio .emit (f"Rifinitura dei tempi saltata: {e }")
            if imp .get ("anticipo_ms"):
                sposta_segmenti (segmenti ,imp ["anticipo_ms"]/1000.0 )
            codice_orig =imp ["lingua"]or rilevata
            orig =blocchi_da_segmenti (segmenti ,imp ["modo"],imp ["limite"],imp ["glossario"],
            imp ["punteggiatura"],imp .get ("regole_tempi"))
            trad =None
            seg_trad =None
            if imp ["traduci"]:
                if codice_orig ==imp ["dest"]:
                    self .messaggio .emit (
                    "L'audio e' gia' nella lingua di destinazione: salto la traduzione.")
                else :
                    testi =[s ["testo"]for s in segmenti ]
                    tradotti =traduci_argos (
                    testi ,codice_orig ,imp ["dest"],self .messaggio .emit )
                    if tradotti ==testi :
                        self .messaggio .emit (
                        "Attenzione: la traduzione e' identica al testo originale. "
                        "Controlla 'Lingua audio' e 'Traduci in'.")
                    seg_trad =[dict (s ,testo =t ,parole =[])
                    for s ,t in zip (segmenti ,tradotti )]
                    trad =blocchi_da_segmenti (seg_trad ,imp ["modo"],imp ["limite"],imp ["glossario"],
                    imp ["punteggiatura"],imp .get ("regole_tempi"))
            self .progresso .emit (100 )
            self .finito .emit ({
            "video":self .video ,
            "orig":orig ,
            "trad":trad ,
            "codice_orig":codice_orig ,
            "codice_dest":imp ["dest"]if trad is not None else None ,
            "modo":imp ["modo"],
            "limite":imp ["limite"],
            "segmenti":segmenti ,
            "segmenti_trad":seg_trad ,
            "modificata":False ,
            })
        except Exception as e :
            testo =str (e )
            if isinstance (e ,ImportError )and e .name :
                pacchetto =PACCHETTI_PIP .get (e .name .split (".")[0 ],e .name )
                testo =f"Manca un modulo. Installalo con:  pip install {pacchetto }"
            self .errore .emit (testo )
        finally :
            if cartella_tmp :
                shutil .rmtree (cartella_tmp ,ignore_errors =True )
class Esecutore (QThread ):
    messaggio =Signal (str )
    progresso =Signal (int )
    finito =Signal (object )
    errore =Signal (str )
    def __init__ (self ,funzione ):
        super ().__init__ ()
        self .funzione =funzione
    def run (self ):
        try :
            self .finito .emit (self .funzione (self .messaggio .emit ,self .progresso .emit ))
        except Exception as e :
            self .errore .emit (str (e ))
MOTORI_INSTALLABILI =[("faster-whisper","faster_whisper"),("openai-whisper","whisper"),
("whisperx","whisperx")]
EXTRA_INSTALLABILI =[("Argos Translate (traduzione)","argostranslate"),
("Demucs (isola la voce)","demucs")]
def modulo_presente (modulo ):
    import importlib .util
    importlib .invalidate_caches ()
    return importlib .util .find_spec (modulo )is not None
def modello_presente (nome ):
    if percorso_modello (nome )!=nome :
        return True
    try :
        from faster_whisper .utils import download_model
        cartella =download_model (nome ,local_files_only =True )
        return os .path .isfile (os .path .join (cartella ,"model.bin"))
    except Exception :
        return False
def installa_componente (tipo ,nome ,messaggio ):
    if tipo =="modello":
        if not modulo_presente ("faster_whisper"):
            raise RuntimeError (T ("Installa prima faster-whisper."))
        from faster_whisper .utils import download_model
        download_model (nome )
        return
    if IN_EXE :
        raise RuntimeError (T ("Questo componente non e' incluso nell'exe."))
    comando =[sys .executable ,"-m","pip","install",PACCHETTI_PIP [nome ]]
    proc =subprocess .Popen (comando ,stdout =subprocess .PIPE ,stderr =subprocess .STDOUT ,
    text =True ,errors ="replace",creationflags =NO_WINDOW )
    _PROCESSI .add (proc )
    ultime =[]
    for riga in proc .stdout :
        if riga .strip ():
            ultime =(ultime +[riga .strip ()])[-3 :]
            messaggio ("\u200b"+riga .strip ())
    proc .wait ()
    _PROCESSI .discard (proc )
    if proc .returncode !=0 :
        raise RuntimeError ("\n".join (ultime ))
class GestoreComponenti (QObject ):
    def __init__ (self ,finestra ):
        super ().__init__ (finestra )
        self .finestra =finestra
        self .presenti ={}
        self .coda =[]
        self .corrente =None
        self .errori =[]
        self .controllo =None
        self .pulsanti ={}
    def elementi (self ):
        return ([("pacchetto",m )for _ ,m in MOTORI_INSTALLABILI +EXTRA_INSTALLABILI ]
        +[("modello",n )for _ ,n in MODELLI ])
    def occupato (self ):
        return self .corrente is not None
    def crea (self ,layout ):
        card ,c =crea_card ("Componenti e modelli")
        self .pulsanti ={}
        def gruppo (titolo ,voci ):
            etichetta =QLabel (titolo )
            etichetta .setStyleSheet ("font-weight: 600; padding-top: 6px;")
            c .addWidget (etichetta )
            for testo ,chiave in voci :
                riga =QHBoxLayout ()
                riga .addWidget (QLabel (testo ),1 )
                bottone =QPushButton ("Installa")
                bottone .setMinimumWidth (110 )
                bottone .clicked .connect (lambda _ =False ,k =chiave :self .installa ([k ]))
                riga .addWidget (bottone )
                c .addLayout (riga )
                self .pulsanti [chiave ]=bottone
        gruppo ("Whisper (motori)",[(t ,("pacchetto",m ))for t ,m in MOTORI_INSTALLABILI ])
        gruppo ("Modelli di trascrizione",[(t ,("modello",n ))for t ,n in MODELLI ])
        gruppo ("Altri componenti",[(t ,("pacchetto",m ))for t ,m in EXTRA_INSTALLABILI ])
        self .bottone_tutti =QPushButton ("Installa tutto")
        self .bottone_tutti .clicked .connect (lambda _ =False :self .installa (self .elementi ()))
        c .addWidget (self .bottone_tutti )
        self .barra =QProgressBar ()
        self .barra .setRange (0 ,0 )
        self .barra .setTextVisible (False )
        c .addWidget (self .barra )
        self .nota =QLabel ("")
        self .nota .setObjectName ("tenue")
        self .nota .setWordWrap (True )
        c .addWidget (self .nota )
        layout .addWidget (card )
        self .aggiorna ()
        self .controlla ()
    def controlla (self ):
        if self .controllo is not None or self .occupato ():
            return
        elementi =self .elementi ()
        self .controllo =Esecutore (lambda messaggio ,progresso :{
        (t ,n ):(modulo_presente (n )if t =="pacchetto"else modello_presente (n ))
        for t ,n in elementi })
        self .controllo .finito .connect (self ._controllato )
        self .finestra .lavori .append (self .controllo )
        self .controllo .finished .connect (self ._pulisci )
        self .controllo .start ()
    def _controllato (self ,presenti ):
        self .presenti =presenti
        self .controllo =None
        self .aggiorna ()
    def _pulisci (self ):
        QTimer .singleShot (200 ,self .finestra .pulisci_lavori )
    def aggiorna (self ):
        pronto =bool (self .presenti )and not self .occupato ()
        mancanti =False
        for chiave ,bottone in self .pulsanti .items ():
            presente =self .presenti .get (chiave ,False )
            bloccato =IN_EXE and chiave [0 ]=="pacchetto"
            if chiave ==self .corrente :
                testo ="Installo..."
            elif chiave in self .coda :
                testo ="In coda"
            elif not self .presenti :
                testo ="Controllo..."
            elif presente :
                testo ="Installato"
            elif bloccato :
                testo ="Non incluso"
            else :
                testo ="Installa"
                mancanti =True
            bottone .setText (testo )
            bottone .setEnabled (pronto and not presente and not bloccato )
        self .bottone_tutti .setEnabled (pronto and mancanti )
        self .barra .setVisible (self .occupato ())
        if self .errori :
            self .nota .setText (T ("Installazione non riuscita:")+"\n"+"\n".join (self .errori ))
        else :
            self .nota .setText ("I modelli valgono per faster-whisper e whisperx. "
            "Con openai-whisper si scaricano al primo utilizzo.")
    def installa (self ,elementi ):
        if self .occupato ():
            return
        if self .finestra .occupato ():
            QMessageBox .information (self .finestra ,T ("Componenti e modelli"),
            T ("Aspetta la fine della trascrizione."))
            return
        self .errori =[]
        self .coda =[k for k in elementi if not self .presenti .get (k )
        and not (IN_EXE and k [0 ]=="pacchetto")]
        self ._prossimo ()
    def _prossimo (self ):
        if not self .coda :
            self .corrente =None
            self .aggiorna ()
            self .controlla ()
            return
        tipo ,nome =self .corrente =self .coda .pop (0 )
        self .aggiorna ()
        self .finestra .scrivi_log (T ("Installo {nome}...",nome =nome ))
        lavoro =Esecutore (lambda messaggio ,progresso :installa_componente (tipo ,nome ,messaggio ))
        lavoro .messaggio .connect (self ._messaggio )
        lavoro .finito .connect (self ._riuscito )
        lavoro .errore .connect (self ._fallito )
        lavoro .finished .connect (self ._pulisci )
        self .finestra .lavori .append (lavoro )
        lavoro .start ()
    def _messaggio (self ,testo ):
        self .finestra .scrivi_log (testo )
    def _riuscito (self ,_ ):
        self .presenti [self .corrente ]=True
        self ._prossimo ()
    def _fallito (self ,testo ):
        if _IN_CHIUSURA :
            return
        self .errori .append (f"{self .corrente [1 ]}: {testo }")
        self .finestra .scrivi_log (self .errori [-1 ])
        self ._prossimo ()
class DialogoGlossario (QDialog ):
    def __init__ (self ,regole ,parent =None ):
        super ().__init__ (parent )
        self .setWindowTitle ("Glossario delle correzioni")
        self .resize (460 ,380 )
        layout =QVBoxLayout (self )
        spiegazione =QLabel ("Se Whisper scrive la parola a sinistra, la sostituisco con quella "
        "a destra in ogni nuova trascrizione. Maiuscole e minuscole non contano.")
        spiegazione .setWordWrap (True )
        layout .addWidget (spiegazione )
        self .tabella =QTableWidget (0 ,2 )
        self .tabella .setHorizontalHeaderLabels (["Se scrive","Scrivi invece"])
        self .tabella .horizontalHeader ().setSectionResizeMode (QHeaderView .ResizeMode .Stretch )
        for da ,a in regole :
            self .aggiungi_riga (da ,a )
        layout .addWidget (self .tabella )
        riga =QHBoxLayout ()
        aggiungi =QPushButton ("Aggiungi riga")
        aggiungi .clicked .connect (lambda _ =False :self .aggiungi_riga ())
        rimuovi =QPushButton ("Rimuovi riga")
        rimuovi .clicked .connect (self .rimuovi_riga )
        riga .addWidget (aggiungi )
        riga .addWidget (rimuovi )
        riga .addStretch (1 )
        layout .addLayout (riga )
        pulsanti =QDialogButtonBox (QDialogButtonBox .StandardButton .Ok
        |QDialogButtonBox .StandardButton .Cancel )
        pulsanti .accepted .connect (self .accept )
        pulsanti .rejected .connect (self .reject )
        layout .addWidget (pulsanti )
    def aggiungi_riga (self ,da ="",a =""):
        r =self .tabella .rowCount ()
        self .tabella .insertRow (r )
        self .tabella .setItem (r ,0 ,QTableWidgetItem (da ))
        self .tabella .setItem (r ,1 ,QTableWidgetItem (a ))
    def rimuovi_riga (self ):
        r =self .tabella .currentRow ()
        if r >=0 :
            self .tabella .removeRow (r )
    def regole (self ):
        risultato =[]
        for r in range (self .tabella .rowCount ()):
            da ,a =self .tabella .item (r ,0 ),self .tabella .item (r ,1 )
            if da is not None and da .text ().strip ():
                risultato .append ((da .text ().strip (),a .text ()if a is not None else ""))
        return risultato
class DialogoTrovaSostituisci (QDialog ):
    def __init__ (self ,esegui ,parent =None ):
        super ().__init__ (parent )
        self .esegui =esegui
        self .setWindowTitle ("Trova e sostituisci")
        layout =QFormLayout (self )
        self .cerca =QLineEdit ()
        self .sostituisci =QLineEdit ()
        self .maiuscole =QCheckBox ("Distingui maiuscole e minuscole")
        self .esito =QLabel ("")
        bottone =QPushButton ("Sostituisci tutto")
        bottone .clicked .connect (self .applica )
        layout .addRow ("Trova",self .cerca )
        layout .addRow ("Sostituisci con",self .sostituisci )
        layout .addRow (self .maiuscole )
        layout .addRow (bottone )
        layout .addRow (self .esito )
    def applica (self ):
        n =self .esegui (self .cerca .text (),self .sostituisci .text (),self .maiuscole .isChecked ())
        self .esito .setText ("1 riga modificata"if n ==1 else f"{n } righe modificate")
class PulsanteColore (QPushButton ):
    def __init__ (self ,esadecimale ):
        super ().__init__ ()
        self .colore =esadecimale
        self .clicked .connect (self .scegli )
        self .aggiorna ()
    def scegli (self ):
        colore =QColorDialog .getColor (QColor (self .colore ),self ,"Scegli il colore")
        if colore .isValid ():
            self .colore =colore .name ().upper ()
            self .aggiorna ()
    def aggiorna (self ):
        self .setText (self .colore )
        testo ="#000000"if QColor (self .colore ).lightness ()>128 else "#FFFFFF"
        self .setStyleSheet (f"background: {self .colore }; color: {testo }; border: 1px solid gray;")
class DialogoStileAss (QDialog ):
    def __init__ (self ,stile ,titolo ,parent =None ):
        super ().__init__ (parent )
        self .setWindowTitle (titolo )
        form =QFormLayout (self )
        self .combo_ris =QComboBox ()
        for nome in RISOLUZIONI :
            self .combo_ris .addItem (nome ,nome )
        self .combo_ris .setCurrentIndex (max (0 ,self .combo_ris .findData (stile ["risoluzione"])))
        self .font =QFontComboBox ()
        self .font .setCurrentFont (QFont (stile ["font"]))
        self .dimensione =QDoubleSpinBox ()
        self .dimensione .setRange (1 ,15 )
        self .dimensione .setSingleStep (0.5 )
        self .dimensione .setDecimals (1 )
        self .dimensione .setSuffix (" % dell'altezza")
        self .dimensione .setValue (stile ["dimensione"])
        self .col_testo =PulsanteColore (stile ["colore"])
        self .col_evid =PulsanteColore (stile ["evidenzia"])
        self .col_contorno =PulsanteColore (stile ["contorno"])
        self .spessore =QSpinBox ()
        self .spessore .setRange (0 ,40 )
        self .spessore .setSuffix (" %")
        self .spessore .setValue (stile ["spessore"])
        self .ombra =QSpinBox ()
        self .ombra .setRange (0 ,20 )
        self .ombra .setSuffix (" %")
        self .ombra .setValue (stile ["ombra"])
        self .check_grassetto =QCheckBox ("Grassetto")
        self .check_grassetto .setChecked (stile ["grassetto"])
        self .check_maiuscolo =QCheckBox ("Tutto maiuscolo")
        self .check_maiuscolo .setChecked (stile ["maiuscolo"])
        self .combo_pos =QComboBox ()
        for testo ,valore in (("In basso","basso"),("Al centro","centro"),("In alto","alto")):
            self .combo_pos .addItem (testo ,valore )
        self .combo_pos .setCurrentIndex (self .combo_pos .findData (stile ["posizione"]))
        self .margine =QSpinBox ()
        self .margine .setRange (0 ,45 )
        self .margine .setSuffix (" % dell'altezza")
        self .margine .setValue (stile ["margine"])
        self .check_karaoke =QCheckBox ("Evidenzia la parola mentre viene detta")
        self .check_karaoke .setChecked (stile ["karaoke"])
        form .addRow ("Formato del video",self .combo_ris )
        form .addRow ("Font",self .font )
        form .addRow ("Dimensione",self .dimensione )
        form .addRow ("Colore del testo",self .col_testo )
        form .addRow ("Colore evidenziato",self .col_evid )
        form .addRow ("Colore del contorno",self .col_contorno )
        form .addRow ("Spessore contorno",self .spessore )
        form .addRow ("Ombra",self .ombra )
        form .addRow (self .check_grassetto )
        form .addRow (self .check_maiuscolo )
        form .addRow ("Posizione",self .combo_pos )
        form .addRow ("Distanza dal bordo",self .margine )
        form .addRow (self .check_karaoke )
        pulsanti =QDialogButtonBox (QDialogButtonBox .StandardButton .Ok
        |QDialogButtonBox .StandardButton .Cancel )
        pulsanti .accepted .connect (self .accept )
        pulsanti .rejected .connect (self .reject )
        form .addRow (pulsanti )
    def stile (self ):
        return {
        "risoluzione":self .combo_ris .currentData (),
        "font":self .font .currentFont ().family (),
        "dimensione":self .dimensione .value (),
        "colore":self .col_testo .colore ,
        "evidenzia":self .col_evid .colore ,
        "contorno":self .col_contorno .colore ,
        "spessore":self .spessore .value (),
        "ombra":self .ombra .value (),
        "grassetto":self .check_grassetto .isChecked (),
        "maiuscolo":self .check_maiuscolo .isChecked (),
        "posizione":self .combo_pos .currentData (),
        "margine":self .margine .value (),
        "karaoke":self .check_karaoke .isChecked (),
        }
class DialogoSilenzi (QDialog ):
    def __init__ (self ,parent =None ):
        super ().__init__ (parent )
        self .setWindowTitle ("Rileva silenzi")
        form =QFormLayout (self )
        self .soglia =QSpinBox ()
        self .soglia .setRange (-60 ,-10 )
        self .soglia .setValue (-35 )
        self .soglia .setSuffix (" dB")
        self .durata =QDoubleSpinBox ()
        self .durata .setRange (0.1 ,5 )
        self .durata .setSingleStep (0.1 )
        self .durata .setValue (0.4 )
        self .durata .setSuffix (" secondi")
        self .cosa =QComboBox ()
        self .cosa .addItem ("Silenzi (le parti da tagliare)","silenzi")
        self .cosa .addItem ("Parlato (le parti da tenere)","parlato")
        nota =QLabel ("Piu' la soglia e' bassa (es. -45 dB), meno silenzi trova.\n"
        "Il file CSV ha tempi in secondi e in HH:MM:SS.mmm.")
        nota .setWordWrap (True )
        form .addRow ("Considera silenzio sotto",self .soglia )
        form .addRow ("Silenzio lungo almeno",self .durata )
        form .addRow ("Esporta",self .cosa )
        form .addRow (nota )
        pulsanti =QDialogButtonBox (QDialogButtonBox .StandardButton .Ok
        |QDialogButtonBox .StandardButton .Cancel )
        pulsanti .accepted .connect (self .accept )
        pulsanti .rejected .connect (self .reject )
        form .addRow (pulsanti )
    def valori (self ):
        return self .soglia .value (),round (self .durata .value (),2 ),self .cosa .currentData ()
class Anteprima (QWidget ):
    posizione =Signal (float )
    durata_cambiata =Signal (float )
    in_riproduzione =Signal (bool )
    def __init__ (self ):
        global MULTIMEDIA
        super ().__init__ ()
        self .player =None
        self .audio =None
        self ._trascino =False
        self ._percorso =None
        self ._ricerca_in_attesa =None
        self ._riproduci_dopo_caricamento =False
        self ._caricamento_in_corso =False
        self ._play_voluto =False
        self ._gen_play =0
        self ._ricarica_tentata =False
        self ._dimensione_video =QSizeF (1280 ,720 )
        layout =QVBoxLayout (self )
        layout .setContentsMargins (0 ,0 ,0 ,0 )
        layout .setSpacing (6 )
        self .scena_video =QGraphicsScene (self )
        self .video =None
        if MULTIMEDIA and QGraphicsVideoItem is not None :
            try :
                self .video =QGraphicsVideoItem ()
                self .video .setAspectRatioMode (Qt .AspectRatioMode .KeepAspectRatio )
                self .scena_video .addItem (self .video )
            except Exception :
                self .video =None
                MULTIMEDIA =False
        self .overlay =OverlaySottotitoli ()
        self .overlay_proxy =self .scena_video .addWidget (self .overlay )
        self .overlay_proxy .setZValue (20 )
        self .overlay_proxy .setPos (0 ,0 )
        self .overlay .setVisible (False )
        self ._imposta_dimensione_video (1280 ,720 )
        if self .video is not None :
            self .video .nativeSizeChanged .connect (self ._video_size_cambiata )
        self .view =QGraphicsView (self .scena_video )
        self .view .setFrameShape (QFrame .Shape .NoFrame )
        self .view .setHorizontalScrollBarPolicy (Qt .ScrollBarPolicy .ScrollBarAlwaysOff )
        self .view .setVerticalScrollBarPolicy (Qt .ScrollBarPolicy .ScrollBarAlwaysOff )
        self .view .setAlignment (Qt .AlignmentFlag .AlignCenter )
        self .view .setBackgroundBrush (QColor ("#08080B"))
        self .view .setTransformationAnchor (QGraphicsView .ViewportAnchor .AnchorViewCenter )
        self .view .setResizeAnchor (QGraphicsView .ViewportAnchor .AnchorViewCenter )
        self .view .installEventFilter (self )
        self .view .setMinimumSize (280 ,210 )
        layout .addWidget (self .view ,1 )
        self .sottotitolo =QLabel ("")
        self .sottotitolo .setWordWrap (True )
        self .sottotitolo .setAlignment (Qt .AlignmentFlag .AlignCenter )
        self .sottotitolo .setMinimumHeight (0 )
        self .sottotitolo .setVisible (False )
        layout .addWidget (self .sottotitolo )
        controlli =QHBoxLayout ()
        self .bottone =QPushButton ("Play")
        self .bottone .setFixedWidth (64 )
        self .bottone .clicked .connect (self .play_pausa )
        self .cursore =QSlider (Qt .Orientation .Horizontal )
        self .cursore .sliderPressed .connect (lambda :setattr (self ,"_trascino",True ))
        self .cursore .sliderReleased .connect (self .fine_trascinamento )
        self .cursore .sliderMoved .connect (self .sposta )
        self .tempo =QLabel ("0:00")
        controlli .addWidget (self .bottone )
        controlli .addWidget (self .cursore ,1 )
        controlli .addWidget (self .tempo )
        layout .addLayout (controlli )
        self .setEnabled (False )
    def _imposta_dimensione_video (self ,larghezza ,altezza ):
        larghezza =max (240 ,int (larghezza ))
        altezza =max (160 ,int (altezza ))
        self ._dimensione_video =QSizeF (larghezza ,altezza )
        if self .video is not None :
            self .video .setSize (self ._dimensione_video )
        self .overlay .setFixedSize (larghezza ,altezza )
        self .overlay_proxy .setGeometry (QRectF (0 ,0 ,larghezza ,altezza ))
        self .overlay_proxy .setPos (0 ,0 )
        self .scena_video .setSceneRect (QRectF (0 ,0 ,larghezza ,altezza ))
        self ._adatta_vista ()
    def _video_size_cambiata (self ,dimensione ):
        try :
            larghezza =float (dimensione .width ())
            altezza =float (dimensione .height ())
        except Exception :
            return
        if larghezza <=0 or altezza <=0 :
            return
        scala =min (1.0 ,1280.0 /max (larghezza ,altezza ))
        self ._imposta_dimensione_video (round (larghezza *scala ),round (altezza *scala ))
    def _adatta_vista (self ):
        if not hasattr (self ,"view"):
            return
        scena =self .scena_video .sceneRect ()
        if not scena .isEmpty ()and self .view .viewport ().width ()>0 and self .view .viewport ().height ()>0 :
            self .view .fitInView (scena ,Qt .AspectRatioMode .KeepAspectRatio )
    def eventFilter (self ,obj ,evento ):
        if obj is self .view and evento .type ()==QEvent .Type .Resize :
            QTimer .singleShot (0 ,self ._adatta_vista )
        return super ().eventFilter (obj ,evento )
    def _crea_audio (self ):
        try :
            return QAudioOutput (self )
        except Exception :
            return None
    def _assicura_player (self ):
        if self .player is None :
            self .player =QMediaPlayer (self )
            try :
                self .audio =self ._crea_audio ()
                if self .audio is not None :
                    self .audio .setVolume (0.85 )
                    self .player .setAudioOutput (self .audio )
            except Exception :
                self .audio =None
            self .player .setVideoOutput (self .video )
            self .player .positionChanged .connect (self .su_posizione )
            self .player .durationChanged .connect (self .su_durata )
            self .player .playbackStateChanged .connect (self .su_stato )
            self .player .mediaStatusChanged .connect (self ._stato_media )
            self .player .errorOccurred .connect (self ._errore_player )
        return self .player
    def _scrivi_errore_player (self ,testo ):
        try :
            percorso =Path (FILE_LOG_ERRORI )
            with open (percorso ,"a",encoding ="utf-8")as f :
                f .write (f"\n[{time .strftime ('%Y-%m-%d %H:%M:%S')}] Qt Multimedia: {testo }\n")
        except Exception :
            pass
    def _errore_player (self ,errore ,descrizione =""):
        descrizione =str (descrizione or "Errore durante la riproduzione video")
        if self .player is not None :
            try :
                stato =self .player .mediaStatus ().name
            except Exception :
                stato ="sconosciuto"
            self ._scrivi_errore_player (f"{errore }: {descrizione } (stato: {stato })")
        self ._caricamento_in_corso =False
        self ._riproduci_dopo_caricamento =False
        self .overlay .imposta_messaggio (f"Errore video: {descrizione }")
    def _pronto (self ):
        if self .player is None :
            return False
        M =QMediaPlayer .MediaStatus
        return self .player .mediaStatus ()in (M .LoadedMedia ,M .BufferedMedia ,M .EndOfMedia )
    def _puo_cercare (self ):
        if self .player is None :
            return False
        M =QMediaPlayer .MediaStatus
        return self .player .mediaStatus ()not in (M .NoMedia ,M .LoadingMedia ,M .InvalidMedia )
    def _avvia (self ):
        if self .player is None :
            return
        self ._play_voluto =True
        self ._gen_play +=1
        gen =self ._gen_play
        self .player .play ()
        QTimer .singleShot (900 ,lambda :self ._ritenta_play (gen ,0 ))
    def _ritenta_play (self ,gen ,tentativo ):
        if self .player is None or gen !=self ._gen_play or not self ._play_voluto :
            return
        if self .player .playbackState ()==QMediaPlayer .PlaybackState .PlayingState :
            return
        M =QMediaPlayer .MediaStatus
        if self .player .mediaStatus ()in (M .InvalidMedia ,M .NoMedia ):
            return
        if tentativo <3 :
            self .player .play ()
            QTimer .singleShot (900 ,lambda :self ._ritenta_play (gen ,tentativo +1 ))
            return
        if self ._ricarica_tentata or not (self ._percorso and Path (self ._percorso ).is_file ()):
            self ._play_voluto =False
            self .overlay .imposta_messaggio ("Il video non parte: riapri la scheda Timeline.")
            return
        self ._ricarica_tentata =True
        self .carica (self ._percorso ,posizione =self .player .position ()/1000.0 ,
        riproduci =True ,forza =True )
    def carica (self ,percorso ,posizione =0.0 ,riproduci =False ,forza =False ):
        percorso =str (percorso )if percorso else None
        if not forza and percorso and percorso ==self ._percorso and self .player is not None :
            stato =self .player .mediaStatus ()
            if stato not in (QMediaPlayer .MediaStatus .InvalidMedia ,QMediaPlayer .MediaStatus .NoMedia ):
                self .vai_a (posizione ,riproduci =riproduci )
                return
        disponibile =bool (MULTIMEDIA and percorso and Path (percorso ).is_file ())
        self .setEnabled (disponibile )
        if not disponibile :
            if self .player is not None :
                self .player .stop ()
                self .player .setSource (QUrl ())
            self ._percorso =None
            self .overlay .imposta_messaggio (
            "Anteprima non disponibile: verifica PySide6 / Qt Multimedia"if not MULTIMEDIA
            else "File video non trovato")
            return
        lettore =self ._assicura_player ()
        self ._percorso =percorso
        self ._ricerca_in_attesa =int (max (0.0 ,float (posizione ))*1000 )
        self ._riproduci_dopo_caricamento =bool (riproduci )
        self ._caricamento_in_corso =True
        self .overlay .imposta_messaggio ("Caricamento video…")
        self ._play_voluto =False
        self ._gen_play +=1
        lettore .stop ()
        lettore .setSource (QUrl .fromLocalFile (percorso ))
        _segno_anteprima (True )
    def _stato_media (self ,stato ):
        if stato ==QMediaPlayer .MediaStatus .InvalidMedia :
            self ._caricamento_in_corso =False
            dettaglio =self .player .errorString ()if self .player is not None else "Formato non supportato"
            self ._errore_player ("InvalidMedia",dettaglio )
            return
        if self .player is None :
            return
        if stato in (QMediaPlayer .MediaStatus .LoadedMedia ,QMediaPlayer .MediaStatus .BufferedMedia ):
            self ._caricamento_in_corso =False
            if self .player .hasVideo ():
                self .overlay .imposta_messaggio ("")
            else :
                self .overlay .imposta_messaggio ("File caricato, ma Qt non rileva una traccia video.")
            if self ._ricerca_in_attesa is not None :
                self .player .setPosition (self ._ricerca_in_attesa )
                self ._ricerca_in_attesa =None
            if self ._riproduci_dopo_caricamento :
                self ._riproduci_dopo_caricamento =False
                self ._avvia ()
    def vai_a (self ,secondi ,riproduci =False ):
        if self .player is None or not self .isEnabled ():
            return
        valore =int (max (0.0 ,float (secondi ))*1000 )
        if self ._puo_cercare ():
            self ._ricerca_in_attesa =None
            fermo =self .player .playbackState ()!=QMediaPlayer .PlaybackState .PlayingState
            if not (fermo and not riproduci and abs (self .player .position ()-valore )<15 ):
                self .player .setPosition (valore )
            if riproduci :
                self ._avvia ()
        else :
            self ._ricerca_in_attesa =valore
            if riproduci :
                self ._riproduci_dopo_caricamento =True
    def play_pausa (self ):
        if self .player is None :
            self .overlay .imposta_messaggio ("Seleziona un video e apri la Timeline")
            return
        M =QMediaPlayer .MediaStatus
        stato_media =self .player .mediaStatus ()
        if self .player .playbackState ()==QMediaPlayer .PlaybackState .PlayingState :
            self ._riproduci_dopo_caricamento =False
            self ._play_voluto =False
            self ._gen_play +=1
            self .player .pause ()
            return
        self ._ricarica_tentata =False
        if self ._caricamento_in_corso and stato_media in (M .NoMedia ,M .LoadingMedia ):
            self ._riproduci_dopo_caricamento =True
            self .overlay .imposta_messaggio ("Caricamento video…")
        elif stato_media in (M .InvalidMedia ,M .NoMedia ):
            if self ._percorso and Path (self ._percorso ).is_file ():
                self .carica (self ._percorso ,posizione =self .player .position ()/1000.0 ,
                riproduci =True ,forza =True )
            else :
                self .overlay .imposta_messaggio ("Il video non e' pronto. Riapri la scheda Timeline.")
        else :
            if stato_media ==M .EndOfMedia :
                self .player .setPosition (0 )
            self ._riproduci_dopo_caricamento =False
            self ._avvia ()
    def su_durata (self ,millisecondi ):
        self .cursore .setRange (0 ,millisecondi )
        self .durata_cambiata .emit (max (0.0 ,millisecondi /1000.0 ))
    def in_riproduzione_ora (self ):
        return bool (getattr (self ,"_in_riproduzione",False ))
    def su_stato (self ,stato ):
        in_riproduzione =stato ==QMediaPlayer .PlaybackState .PlayingState
        self .bottone .setText ("Pausa"if in_riproduzione else "Play")
        self ._in_riproduzione =in_riproduzione
        self .in_riproduzione .emit (in_riproduzione )
        if hasattr (self ,"overlay"):
            self .overlay .imposta_cornice (not in_riproduzione )
    def su_posizione (self ,ms ):
        if not self ._trascino :
            self .cursore .setValue (ms )
        secondi =ms //1000
        self .tempo .setText (f"{secondi //60 }:{secondi %60 :02}")
        self .posizione .emit (ms /1000 )
    def sposta (self ,valore ):
        if self .player is not None :
            self .vai_a (float (valore )/1000.0 )
    def fine_trascinamento (self ):
        self ._trascino =False
        self .sposta (self .cursore .value ())
    def imposta_testo (self ,testo ):
        _QLabel .setText (self .sottotitolo ,testo )
    def ferma (self ):
        self ._riproduci_dopo_caricamento =False
        self ._play_voluto =False
        self ._gen_play +=1
        if self .player is not None :
            self .player .pause ()
    def scarica (self ):
        self ._riproduci_dopo_caricamento =False
        self ._play_voluto =False
        self ._caricamento_in_corso =False
        self ._ricerca_in_attesa =None
        self ._gen_play +=1
        if self .player is not None :
            self .player .stop ()
            self .player .setSource (QUrl ())
        self ._percorso =None
        self .overlay .imposta_messaggio ("")
        self .cursore .setRange (0 ,0 )
        self .tempo .setText ("0:00")
        self .setEnabled (False )
class OverlaySottotitoli (QWidget ):
    posizione_cambiata =Signal (float ,float )
    def __init__ (self ,parent =None ):
        super ().__init__ (parent )
        self .setMouseTracking (True )
        self .setAttribute (Qt .WidgetAttribute .WA_TranslucentBackground ,True )
        self .setAttribute (Qt .WidgetAttribute .WA_NoSystemBackground ,True )
        self .setStyleSheet ("background: transparent;")
        self .messaggio =""
        self .testo =""
        self .tempi =None
        self .stile =dict (STILE_ASS_BASE )
        self .tempo =0.0
        self .inizio_testo =0.0
        self .mostra_cornice =True
        self ._area_testo =QRectF ()
        self ._trascina =False
        self .setMinimumSize (0 ,0 )
        self ._base_tempo ,self ._base_orologio =0.0 ,time .monotonic ()
        self ._fluido =QTimer (self )
        self ._fluido .setTimerType (Qt .TimerType .PreciseTimer )
        self ._fluido .setInterval (16 )
        self ._fluido .timeout .connect (self ._fotogramma )
    def _tempo_stimato (self ):
        return self ._base_tempo +min (0.3 ,time .monotonic ()-self ._base_orologio )
    def _fotogramma (self ):
        if not self .isVisible ()or self .stile .get ("animazione","nessuna")=="nessuna":
            return
        stima =max (self .tempo ,self ._tempo_stimato ())
        inizi =[self .inizio_testo ]
        if self .stile .get ("una_parola")and self .tempi :
            inizi +=[a for a ,_ in self .tempi ]
        durata =float (self .stile .get ("durata_animazione",240 ))/1000
        prima =self .tempo
        self .tempo =stima
        if any (a <=stima and prima <=a +durata +0.05 for a in inizi ):
            self .update ()
    def imposta_messaggio (self ,messaggio ):
        self .messaggio =str (messaggio or "")
        self .setVisible (bool (self .messaggio or self .testo .strip ()))
        if self .isVisible ():
            self .raise_ ()
        self .update ()
    def imposta (self ,testo ,stile ,tempo =0.0 ,inizio_testo =0.0 ,tempi =None ):
        self .messaggio =""
        self .testo =testo or ""
        self .tempi =tempi
        if not self .testo .strip ():
            self ._area_testo =QRectF ()
        self .stile =dict (STILE_ASS_BASE ,**(stile or {}))
        nuovo =float (tempo or 0.0 )
        stima =self ._tempo_stimato ()
        self ._base_tempo ,self ._base_orologio =nuovo ,time .monotonic ()
        in_corsa =self ._fluido .isActive ()and 0 <=stima -nuovo <0.15
        self .tempo =stima if in_corsa else nuovo
        self .inizio_testo =float (inizio_testo or 0.0 )
        self .setVisible (bool (self .testo .strip ()or self .messaggio ))
        if self .isVisible ():
            self .raise_ ()
        self .update ()
    def imposta_cornice (self ,visibile ):
        self .mostra_cornice =bool (visibile )
        if self .mostra_cornice :
            self ._fluido .stop ()
        else :
            self ._base_orologio =time .monotonic ()
            self ._fluido .start ()
        self .update ()
    @staticmethod
    def _impagina (parole ,font ,larghezza_max ):
        fm =QFontMetricsF (font )
        spazio =fm .horizontalAdvance (" ")
        righe ,larghezze =[[]],[0.0 ]
        for i ,parola in enumerate (parole ):
            larghezza =fm .horizontalAdvance (parola )
            extra =spazio if righe [-1 ]else 0.0
            if righe [-1 ]and larghezze [-1 ]+extra +larghezza >larghezza_max :
                righe .append ([])
                larghezze .append (0.0 )
                extra =0.0
            righe [-1 ].append ((i ,parola ,larghezza ))
            larghezze [-1 ]+=extra +larghezza
        return righe ,larghezze ,fm .height (),fm .ascent (),spazio
    def paintEvent (self ,evento ):
        p =QPainter (self )
        p .setRenderHint (QPainter .RenderHint .Antialiasing )
        p .setRenderHint (QPainter .RenderHint .TextAntialiasing )
        if not self .testo .strip ():
            if self .messaggio :
                area_msg =QRectF (self .rect ()).adjusted (12 ,12 ,-12 ,-12 )
                p .setPen (Qt .PenStyle .NoPen )
                p .setBrush (QColor (0 ,0 ,0 ,165 ))
                box =QRectF (area_msg .center ().x ()-min (300 ,area_msg .width ()*0.8 )/2 ,
                area_msg .center ().y ()-24 ,
                min (300 ,area_msg .width ()*0.8 ),48 )
                p .drawRoundedRect (box ,8 ,8 )
                p .setPen (QColor ("#FFFFFF"))
                p .drawText (box .adjusted (10 ,4 ,-10 ,-4 ),
                int (Qt .AlignmentFlag .AlignCenter |Qt .TextFlag .TextWordWrap ),
                self .messaggio )
            return
        stile =self .stile
        area =QRectF (self .rect ()).adjusted (6 ,6 ,-6 ,-6 )
        dimensione =max (8 ,round (area .height ()*float (stile .get ("dimensione",4.5 ))/100 ))
        font =QFont (stile .get ("font","Arial"))
        font .setPixelSize (dimensione )
        font .setBold (bool (stile .get ("grassetto",True )))
        font .setItalic (bool (stile .get ("corsivo")))
        testo =self .testo .upper ()if stile .get ("maiuscolo")else self .testo
        parole =testo .split ()
        if not parole :
            return
        cx =area .left ()+area .width ()*float (stile .get ("pos_x",50 ))/100
        cy =area .top ()+area .height ()*float (stile .get ("pos_y",86 ))/100
        allinea =stile .get ("allineamento","centro")
        colori_tutti =colori_parole (parole ,stile )
        inizio_anim =self .inizio_testo
        una_parola =bool (stile .get ("una_parola"))
        if una_parola :
            k_parola =0
            if self .tempi and len (self .tempi )==len (parole ):
                k_parola =max ([k for k ,(inizio ,_ )in enumerate (self .tempi )
                if inizio <=self .tempo ]or [0 ])
                if k_parola >0 :
                    inizio_anim =self .tempi [k_parola ][0 ]
            parole ,colori_tutti =[parole [k_parola ]],[colori_tutti [k_parola ]]
        righe ,larghezze ,altezza_riga ,ascent ,spazio =self ._impagina (
        parole ,font ,area .width ()*0.88 )
        altezza_blocco =altezza_riga *len (righe )
        larghezza_blocco =max (larghezze )
        sinistra =cx if allinea =="sinistra"else (
        cx -larghezza_blocco if allinea =="destra"else cx -larghezza_blocco /2 )
        top =cy -altezza_blocco /2
        self ._area_testo =QRectF (sinistra ,top ,larghezza_blocco ,altezza_blocco )
        evidenziata =-1
        if (stile .get ("karaoke")and not una_parola and self .tempi
        and len (self .tempi )==len (parole )):
            evidenziata =max ([k for k ,(inizio ,_ )in enumerate (self .tempi )
            if inizio <=self .tempo ]or [0 ])
        colori_regola =[QColor (c )if c else None for c in colori_tutti ]
        tracciati =[]
        righe_box =[]
        box_parole ={}
        onda =stile .get ("animazione")=="onda"
        durata_ms =max (80 ,float (stile .get ("durata_animazione",240 )))
        passati_ms =(self .tempo -inizio_anim )*1000
        totale_lettere ,n_lettera =sum (len (w )for w in parole ),0
        metriche =QFontMetricsF (font )
        for numero ,riga in enumerate (righe ):
            if allinea =="sinistra":
                x =cx
            elif allinea =="destra":
                x =cx -larghezze [numero ]
            else :
                x =cx -larghezze [numero ]/2
            y =top +numero *altezza_riga +ascent
            righe_box .append (QRectF (x ,top +numero *altezza_riga ,larghezze [numero ],altezza_riga ))
            for i ,parola ,larghezza in riga :
                percorso =QPainterPath ()
                if not onda :
                    percorso .addText (x ,y ,font ,parola )
                for j ,c in enumerate (parola if onda else ""):
                    a ,b ,f =onda_lettera (n_lettera ,totale_lettere ,durata_ms )
                    n_lettera +=1
                    if passati_ms <=a :
                        continue
                    if passati_ms <b :
                        sy =0.4 +0.95 *(passati_ms -a )/max (1 ,b -a )
                    else :
                        sy =1.35 -0.35 *min (1.0 ,(passati_ms -b )/max (1 ,f -b ))
                    lettera =QPainterPath ()
                    lettera .addText (0 ,0 ,font ,c )
                    dx =x +metriche .horizontalAdvance (parola [:j ])
                    percorso .addPath (QTransform (1 ,0 ,0 ,sy ,dx ,y ).map (lettera ))
                tracciati .append ((i ,percorso ))
                box_parole [i ]=QRectF (x ,top +numero *altezza_riga ,larghezza ,altezza_riga )
                x +=larghezza +spazio
        durata =max (0.08 ,float (stile .get ("durata_animazione",240 ))/1000 )
        progresso =max (0.0 ,min (1.0 ,(self .tempo -inizio_anim )/durata ))
        anim =stile .get ("animazione","nessuna")
        scala ,opacita ,spostamento_y ,spostamento_x =1.0 ,1.0 ,0.0 ,0.0
        if anim =="pop":
            scala =0.62 +0.38 *progresso
        elif anim =="fade":
            opacita =progresso
        elif anim =="salita":
            spostamento_y =(1.0 -progresso )*area .height ()*0.055
        elif anim =="slam":
            scala =1.65 -0.65 *progresso **0.5
            opacita =min (1.0 ,progresso /0.45 )
        elif anim =="scorri":
            spostamento_x =-(1.0 -progresso )*area .width ()*0.10
            opacita =progresso
        elif anim =="sfarfallio":
            opacita =visibilita_sfarfallio (progresso )
        elif anim =="rimbalzo":
            scala =((0.70 +0.45 *min (1.0 ,progresso *2 ))if progresso <0.5
            else (1.15 -0.15 *(progresso -0.5 )*2 ))
        bordo =QColor (stile .get ("contorno","#000000"))
        colore =QColor (stile .get ("colore","#FFFFFF"))
        colore_evid =QColor (stile .get ("evidenzia","#FFD800"))
        spessore =dimensione *float (stile .get ("spessore",9 ))/100
        ombra =dimensione *float (stile .get ("ombra",3 ))/100
        p .save ()
        p .setOpacity (opacita )
        centro =self ._area_testo .center ()
        p .translate (centro .x ()+spostamento_x ,centro .y ()+spostamento_y )
        p .rotate (-float (stile .get ("rotazione",0 )or 0 ))
        p .scale (scala ,scala )
        p .translate (-centro .x (),-centro .y ())
        scatola =bool (stile .get ("sfondo"))
        if scatola :
            colore_box =QColor (stile .get ("col_sfondo","#000000"))
            colore_box .setAlpha (round (255 *int (stile .get ("opacita_sfondo",70 ))/100 ))
            margine_box =dimensione *0.22
            p .setPen (Qt .PenStyle .NoPen )
            p .setBrush (colore_box )
            for r in righe_box :
                p .drawRect (r .adjusted (-margine_box ,-margine_box ,margine_box ,margine_box ))
        if (stile .get ("riquadro_parola")and not scatola and evidenziata in box_parole ):
            r =box_parole [evidenziata ].adjusted (-dimensione *0.22 ,-dimensione *0.06 ,
            dimensione *0.22 ,dimensione *0.06 )
            p .setPen (Qt .PenStyle .NoPen )
            p .setBrush (QColor (stile .get ("col_riquadro_parola","#7C3AED")))
            p .drawRoundedRect (r ,r .height ()*0.32 ,r .height ()*0.32 )
        if stile .get ("glow")and not scatola :
            forza =max (0 ,min (100 ,int (stile .get ("intensita_glow",50 ))))
            extra =dimensione *(0.08 +0.30 *forza /100 )
            passi =10
            p .setBrush (Qt .BrushStyle .NoBrush )
            for k in range (passi ,0 ,-1 ):
                for i ,percorso in tracciati :
                    if stile .get ("glow_come_testo"):
                        col_g =QColor (colore_evid if i ==evidenziata else (colori_regola [i ]or colore ))
                    else :
                        col_g =QColor (stile .get ("col_glow","#FFFFFF"))
                    col_g .setAlpha (round (30 *int (stile .get ("opacita_glow",100 ))/100 ))
                    p .setPen (QPen (col_g ,2 *(spessore +extra *k /passi ),Qt .PenStyle .SolidLine ,
                    Qt .PenCapStyle .RoundCap ,Qt .PenJoinStyle .RoundJoin ))
                    p .drawPath (percorso )
        if ombra >0 and not scatola and not stile .get ("glow"):
            for _ ,percorso in tracciati :
                p .setPen (QPen (QColor (0 ,0 ,0 ,150 ),2 *spessore ,Qt .PenStyle .SolidLine ,
                Qt .PenCapStyle .RoundCap ,Qt .PenJoinStyle .RoundJoin ))
                p .setBrush (QColor (0 ,0 ,0 ,150 ))
                p .drawPath (percorso .translated (ombra ,ombra ))
        if spessore >0 and not scatola :
            p .setBrush (Qt .BrushStyle .NoBrush )
            p .setPen (QPen (bordo ,2 *spessore ,Qt .PenStyle .SolidLine ,
            Qt .PenCapStyle .RoundCap ,Qt .PenJoinStyle .RoundJoin ))
            for _ ,percorso in tracciati :
                p .drawPath (percorso )
        p .setPen (Qt .PenStyle .NoPen )
        for i ,percorso in tracciati :
            p .setBrush (colore_evid if i ==evidenziata else (colori_regola [i ]or colore ))
            p .drawPath (percorso )
        p .restore ()
        if self .mostra_cornice :
            p .setPen (QPen (QColor (255 ,255 ,255 ,110 ),1 ,Qt .PenStyle .DashLine ))
            p .setBrush (Qt .BrushStyle .NoBrush )
            p .drawRoundedRect (self ._area_testo .adjusted (-8 ,-6 ,8 ,6 ),5 ,5 )
    def mousePressEvent (self ,evento ):
        if (evento .button ()==Qt .MouseButton .LeftButton
        and self ._area_testo .adjusted (-18 ,-18 ,18 ,18 ).contains (evento .position ())):
            self ._trascina =True
            self .setCursor (Qt .CursorShape .ClosedHandCursor )
            evento .accept ()
            return
        super ().mousePressEvent (evento )
    def mouseMoveEvent (self ,evento ):
        if self ._trascina :
            area =QRectF (self .rect ()).adjusted (6 ,6 ,-6 ,-6 )
            if area .width ()>0 and area .height ()>0 :
                x =max (0.0 ,min (100.0 ,(evento .position ().x ()-area .left ())/area .width ()*100 ))
                y =max (0.0 ,min (100.0 ,(evento .position ().y ()-area .top ())/area .height ()*100 ))
                self .stile ["pos_x"],self .stile ["pos_y"]=x ,y
                self .posizione_cambiata .emit (x ,y )
                self .update ()
            evento .accept ()
            return
        if self ._area_testo .adjusted (-18 ,-18 ,18 ,18 ).contains (evento .position ()):
            self .setCursor (Qt .CursorShape .OpenHandCursor )
        else :
            self .unsetCursor ()
        super ().mouseMoveEvent (evento )
    def mouseReleaseEvent (self ,evento ):
        if self ._trascina :
            self ._trascina =False
            self .setCursor (Qt .CursorShape .OpenHandCursor )
            evento .accept ()
            return
        super ().mouseReleaseEvent (evento )
PRESET_STILI =[
("Shorts",{"font":"Arial","dimensione":4.8 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#000000","spessore":10 ,"ombra":3 ,"grassetto":True ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":68.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":220 ,"karaoke":True }),
("Standard",{"font":"Arial","dimensione":3.8 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#000000","spessore":7 ,"ombra":2 ,"grassetto":False ,
"maiuscolo":False ,"pos_x":50.0 ,"pos_y":88.0 ,"allineamento":"centro",
"animazione":"nessuna","durata_animazione":240 ,"karaoke":False }),
("Giallo",{"font":"Arial","dimensione":4.5 ,"colore":"#FFD800","evidenzia":"#FFFFFF",
"contorno":"#000000","spessore":9 ,"ombra":3 ,"grassetto":True ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":84.0 ,"allineamento":"centro",
"animazione":"nessuna","durata_animazione":240 ,"karaoke":False }),
("Neon",{"font":"Arial","dimensione":4.5 ,"colore":"#7DF9FF","evidenzia":"#FF4FD8",
"contorno":"#0A2A66","spessore":12 ,"ombra":5 ,"grassetto":True ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":76.0 ,"allineamento":"centro",
"animazione":"fade","durata_animazione":260 ,"karaoke":False }),
("Rimbalzo",{"font":"Arial","dimensione":5.0 ,"colore":"#FFFFFF","evidenzia":"#FF3D81",
"contorno":"#1A1A1A","spessore":10 ,"ombra":3 ,"grassetto":True ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":60.0 ,"allineamento":"centro",
"animazione":"rimbalzo","durata_animazione":320 ,"karaoke":True }),
("Glow",{"font":"Arial Black","dimensione":5.0 ,"colore":"#FFFFFF","evidenzia":"#FF2A2A",
"contorno":"#2B2B2B","spessore":7 ,"ombra":0 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":62.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":200 ,"karaoke":True ,
"glow":True ,"col_glow":"#FFFFFF","glow_come_testo":True ,"intensita_glow":32 ,
"opacita_glow":55 }),
("Glow rosso",{"font":"Arial Black","dimensione":5.0 ,"colore":"#FF2A2A","evidenzia":"#FFFFFF",
"contorno":"#FFFFFF","spessore":6 ,"ombra":0 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":62.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":200 ,"karaoke":False ,
"glow":True ,"col_glow":"#FF2A2A","intensita_glow":60 }),
("Glow neon",{"font":"Arial Black","dimensione":4.8 ,"colore":"#E8FFFF","evidenzia":"#FF4FD8",
"contorno":"#0A2A66","spessore":6 ,"ombra":0 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":70.0 ,"allineamento":"centro",
"animazione":"fade","durata_animazione":260 ,"karaoke":True ,
"glow":True ,"col_glow":"#27D8FF","intensita_glow":70 }),
("Classico bold",{"font":"Arial Black","dimensione":4.8 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#000000","spessore":10 ,"ombra":3 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":70.0 ,"allineamento":"centro",
"animazione":"nessuna","durata_animazione":240 ,"karaoke":False }),
("Impatto giallo",{"font":"Impact","dimensione":6.0 ,"colore":"#FFD800","evidenzia":"#FFFFFF",
"contorno":"#000000","spessore":10 ,"ombra":3 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":62.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":200 ,"karaoke":False }),
("Karaoke riquadro",{"font":"Arial Black","dimensione":4.6 ,"colore":"#FFFFFF","evidenzia":"#FFFFFF",
"contorno":"#000000","spessore":3 ,"ombra":0 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":68.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":200 ,"karaoke":True ,
"riquadro_parola":True ,"col_riquadro_parola":"#7C3AED"}),
("Etichetta bianca",{"font":"Verdana","dimensione":3.8 ,"colore":"#111111","evidenzia":"#111111",
"contorno":"#FFFFFF","spessore":0 ,"ombra":0 ,"grassetto":True ,
"maiuscolo":False ,"pos_x":50.0 ,"pos_y":80.0 ,"allineamento":"centro",
"animazione":"salita","durata_animazione":260 ,"karaoke":False ,
"sfondo":True ,"col_sfondo":"#FFFFFF","opacita_sfondo":100 }),
("Neon ciano",{"font":"Arial Black","dimensione":4.8 ,"colore":"#00E5FF","evidenzia":"#FFFFFF",
"contorno":"#E6FFFF","spessore":3 ,"ombra":0 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":70.0 ,"allineamento":"centro",
"animazione":"sfarfallio","durata_animazione":450 ,"karaoke":False ,
"glow":True ,"col_glow":"#00B8D4","intensita_glow":60 ,"opacita_glow":70 }),
("Gaming inclinato",{"font":"Arial Black","dimensione":5.0 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#000000","spessore":10 ,"ombra":4 ,"grassetto":False ,
"corsivo":True ,"rotazione":5.0 ,"maiuscolo":True ,"pos_x":50.0 ,"pos_y":64.0 ,
"allineamento":"centro","animazione":"slam","durata_animazione":260 ,
"karaoke":False ,"colora_fine":"sottotitolo","col_fine":"#FF3030"}),
("Parola singola",{"font":"Impact","dimensione":9.0 ,"colore":"#3DDC57","evidenzia":"#FFFFFF",
"contorno":"#000000","spessore":12 ,"ombra":4 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":50.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":160 ,"karaoke":False ,
"una_parola":True }),
("Ondeggiante",{"font":"Bangers","dimensione":6.0 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#111111","spessore":10 ,"ombra":3 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":62.0 ,"allineamento":"centro",
"animazione":"onda","durata_animazione":700 ,"karaoke":False }),
("Verde/Rosso",{"font":"Impact","dimensione":6.0 ,"colore":"#FFFFFF","evidenzia":"#FFD800",
"contorno":"#000000","spessore":11 ,"ombra":4 ,"grassetto":False ,
"maiuscolo":True ,"pos_x":50.0 ,"pos_y":56.0 ,"allineamento":"centro",
"animazione":"pop","durata_animazione":200 ,"karaoke":False ,
"colora_parole":True ,"col_verde":"#2EE86B","col_rosso":"#FF3B3B"}),
]
def icona_preset (stile ):
    pixmap =QPixmap (96 ,48 )
    pixmap .fill (QColor (38 ,41 ,50 ))
    p =QPainter (pixmap )
    p .setRenderHint (QPainter .RenderHint .Antialiasing )
    font =QFont (stile .get ("font","Arial"))
    font .setPixelSize (26 )
    font .setBold (bool (stile .get ("grassetto",True )))
    font .setItalic (bool (stile .get ("corsivo")))
    lettere =("A","A")if stile .get ("maiuscolo")else ("A","a")
    fm =QFontMetricsF (font )
    x =(96 -fm .horizontalAdvance ("".join (lettere )))/2
    y =24 +(fm .ascent ()-fm .descent ())/2
    spessore =max (1.0 ,26 *float (stile .get ("spessore",9 ))/100 )
    base =QColor (stile .get ("colore","#FFFFFF"))
    if stile .get ("colora_parole"):
        colori =(QColor (stile .get ("col_verde","#3DDC57")),QColor (stile .get ("col_rosso","#FF3B3B")))
    elif stile .get ("colora_fine","nessuna")!="nessuna":
        colori =(base ,QColor (stile .get ("col_fine","#FFD800")))
    elif stile .get ("colora_numeri"):
        colori =(base ,QColor (stile .get ("col_numeri","#7DF9FF")))
    else :
        colori =(base ,QColor (stile .get ("evidenzia","#FFD800"))if stile .get ("karaoke")else base )
    tracciati =[]
    x_inizio =x
    for lettera ,colore in zip (lettere ,colori ):
        percorso =QPainterPath ()
        percorso .addText (x ,y ,font ,lettera )
        tracciati .append ((percorso ,colore ))
        x +=fm .horizontalAdvance (lettera )
    scatola =bool (stile .get ("sfondo"))
    if stile .get ("riquadro_parola")and stile .get ("karaoke"):
        p .setPen (Qt .PenStyle .NoPen )
        p .setBrush (QColor (stile .get ("col_riquadro_parola","#7C3AED")))
        p .drawRoundedRect (QRectF (x_inizio +fm .horizontalAdvance (lettere [0 ])-3 ,24 -fm .height ()/2 +3 ,
        fm .horizontalAdvance (lettere [1 ])+6 ,fm .height ()-6 ),8 ,8 )
    if scatola :
        colore_box =QColor (stile .get ("col_sfondo","#000000"))
        colore_box .setAlpha (max (160 ,round (255 *int (stile .get ("opacita_sfondo",70 ))/100 )))
        p .setPen (Qt .PenStyle .NoPen )
        p .setBrush (colore_box )
        p .drawRect (QRectF (x_inizio -7 ,24 -fm .height ()/2 ,x -x_inizio +14 ,fm .height ()))
    else :
        p .setBrush (Qt .BrushStyle .NoBrush )
        if stile .get ("glow"):
            for k in range (6 ,0 ,-1 ):
                for percorso ,colore_lettera in tracciati :
                    col_g =QColor (colore_lettera if stile .get ("glow_come_testo")
                    else stile .get ("col_glow","#FFFFFF"))
                    col_g .setAlpha (round (34 *int (stile .get ("opacita_glow",100 ))/100 ))
                    p .setPen (QPen (col_g ,2 *(spessore +5 *k /6 ),Qt .PenStyle .SolidLine ,
                    Qt .PenCapStyle .RoundCap ,Qt .PenJoinStyle .RoundJoin ))
                    p .drawPath (percorso )
        p .setPen (QPen (QColor (stile .get ("contorno","#000000")),2 *spessore ,
        Qt .PenStyle .SolidLine ,Qt .PenCapStyle .RoundCap ,Qt .PenJoinStyle .RoundJoin ))
        for percorso ,_ in tracciati :
            p .drawPath (percorso )
    p .setPen (Qt .PenStyle .NoPen )
    for percorso ,colore in tracciati :
        p .setBrush (colore )
        p .drawPath (percorso )
    p .end ()
    return pixmap
class SliderValore (QWidget ):
    valueChanged =Signal (float )
    def __init__ (self ,minimo ,massimo ,passo =1 ,decimali =0 ,suffisso ="",tasto =None ,pagina =None ,
    zero =None ):
        super ().__init__ ()
        self ._passo ,self ._decimali ,self ._suffisso =passo ,decimali ,suffisso
        self ._zero =zero
        self .slider =QSlider (Qt .Orientation .Horizontal )
        self .slider .setRange (int (round (minimo /passo )),int (round (massimo /passo )))
        if tasto :
            self .slider .setSingleStep (tasto )
        if pagina :
            self .slider .setPageStep (pagina )
        self .etichetta =_QLabel ("")
        self .etichetta .setMinimumWidth (88 )
        self .etichetta .setAlignment (Qt .AlignmentFlag .AlignRight |Qt .AlignmentFlag .AlignVCenter )
        layout =QHBoxLayout (self )
        layout .setContentsMargins (0 ,0 ,0 ,0 )
        layout .setSpacing (8 )
        layout .addWidget (self .slider ,1 )
        layout .addWidget (self .etichetta )
        self .slider .valueChanged .connect (self ._mosso )
        self ._mosso (self .slider .value ())
    def value (self ):
        v =self .slider .value ()*self ._passo
        return round (v ,self ._decimali )if self ._decimali else int (round (v ))
    def setValue (self ,valore ):
        self .slider .setValue (int (round (float (valore )/self ._passo )))
    def _mosso (self ,_ ):
        v =self .value ()
        testo =f"{v :.{self ._decimali }f}"
        if LINGUA_UI !="en":
            testo =testo .replace (".",",")
        if self ._zero and v ==0 :
            self .etichetta .setText (T (self ._zero ))
        else :
            self .etichetta .setText (f"{testo } {self ._suffisso }".strip ())
        self .valueChanged .emit (float (v ))
class PannelloStile (QWidget ):
    stile_cambiato =Signal (dict )
    ANIMAZIONI =(("Nessuna","nessuna"),("Pop","pop"),("Dissolvenza","fade"),
    ("Salita","salita"),("Rimbalzo","rimbalzo"),
    ("Impatto","slam"),("Scorrimento","scorri"),
    ("Sfarfallio neon","sfarfallio"),
    ("Ondeggiante","onda"))
    POSIZIONI =(("Alto",14.0 ),("Centro",50.0 ),("Basso",86.0 ))
    def __init__ (self ,stile ,parent =None ):
        super ().__init__ (parent )
        self ._blocco =True
        self ._stile =dict (STILE_ASS_BASE ,**(stile or {}))
        self .setMinimumWidth (330 )
        esterno =QVBoxLayout (self )
        esterno .setContentsMargins (0 ,0 ,0 ,0 )
        area =QScrollArea ()
        self ._area =area
        area .setWidgetResizable (True )
        area .setFrameShape (QFrame .Shape .NoFrame )
        area .setHorizontalScrollBarPolicy (Qt .ScrollBarPolicy .ScrollBarAlwaysOff )
        contenuto =QWidget ()
        layout =QVBoxLayout (contenuto )
        layout .setContentsMargins (2 ,2 ,12 ,2 )
        layout .setSpacing (10 )
        area .setWidget (contenuto )
        esterno .addWidget (area )
        griglia_w =QWidget ()
        griglia =QGridLayout (griglia_w )
        griglia .setContentsMargins (0 ,2 ,0 ,2 )
        griglia .setSpacing (5 )
        self ._bottoni_preset =[]
        for n ,(nome ,preset )in enumerate (PRESET_STILI ):
            bottone =QToolButton ()
            bottone .setIcon (QIcon (icona_preset (dict (STILE_ASS_BASE ,**preset ))))
            bottone .setIconSize (QSize (62 ,31 ))
            bottone .setFixedSize (70 ,40 )
            bottone .setCheckable (True )
            bottone .setToolTip (T (nome ))
            bottone .clicked .connect (lambda _ =False ,p =preset :self .applica_preset (p ))
            griglia .addWidget (bottone ,n //4 ,n %4 )
            self ._bottoni_preset .append ((nome ,preset ,bottone ))
        griglia .setColumnStretch (4 ,1 )
        self .sez_preset =Sezione ("Stili pronti",griglia_w )
        self .sez_preset .bottone .setChecked (True )
        layout .addWidget (self .sez_preset )
        titolo =QLabel ("Personalizza")
        titolo .setObjectName ("titoloCard")
        layout .addWidget (titolo )
        form =QFormLayout ()
        form .setSpacing (8 )
        self .combo_font =QFontComboBox ()
        self .slider_dim =QSlider (Qt .Orientation .Horizontal )
        self .slider_dim .setRange (20 ,100 )
        self .etichetta_dim =QLabel ("4.5%")
        self .etichetta_dim .setMinimumWidth (46 )
        riga_dim =QHBoxLayout ()
        riga_dim .addWidget (self .slider_dim ,1 )
        riga_dim .addWidget (self .etichetta_dim )
        self .col_testo =PulsanteColore (self ._stile ["colore"])
        self .col_contorno =PulsanteColore (self ._stile ["contorno"])
        self .col_evid =PulsanteColore (self ._stile ["evidenzia"])
        self .gruppo_pos =QButtonGroup (self )
        self .bottoni_pos =[]
        riga_pos =QHBoxLayout ()
        for nome ,y in self .POSIZIONI :
            bottone =QPushButton (nome )
            bottone .setCheckable (True )
            self .gruppo_pos .addButton (bottone )
            bottone .clicked .connect (lambda _ =False ,y =y :self ._clic_posizione (y ))
            riga_pos .addWidget (bottone )
            self .bottoni_pos .append ((bottone ,y ))
        self .combo_anim =QComboBox ()
        for nome ,valore in self .ANIMAZIONI :
            self .combo_anim .addItem (nome ,valore )
        self .check_maiuscolo =QCheckBox ("Tutto maiuscolo")
        self .check_karaoke =QCheckBox ("Evidenzia la parola mentre viene detta")
        form .addRow ("Font",self .combo_font )
        form .addRow ("Dimensione",riga_dim )
        form .addRow ("Colore del testo",self .col_testo )
        form .addRow ("Colore del contorno",self .col_contorno )
        form .addRow ("Posizione",riga_pos )
        form .addRow ("Animazione",self .combo_anim )
        form .addRow (self .check_maiuscolo )
        form .addRow (self .check_karaoke )
        form .addRow ("Colore evidenziato",self .col_evid )
        layout .addLayout (form )
        suggerimento =QLabel ("Puoi anche trascinare il testo nell'anteprima del video.")
        suggerimento .setObjectName ("tenue")
        suggerimento .setWordWrap (True )
        layout .addWidget (suggerimento )
        colori =QWidget ()
        fc =QFormLayout (colori )
        fc .setContentsMargins (0 ,0 ,0 ,0 )
        fc .setSpacing (8 )
        fc .setRowWrapPolicy (QFormLayout .RowWrapPolicy .WrapLongRows )
        self .check_parole =QCheckBox ("Colora le parole chiave (verdi e rosse)")
        self .col_verde =PulsanteColore (self ._stile ["col_verde"])
        self .col_rosso =PulsanteColore (self ._stile ["col_rosso"])
        self .testo_verdi =QLineEdit ()
        self .testo_rosse =QLineEdit ()
        self .combo_fine =QComboBox ()
        for nome ,valore in (("Non colorare","nessuna"),
        ("Ultima parola di ogni frase","frase"),
        ("Ultima parola di ogni sottotitolo","sottotitolo")):
            self .combo_fine .addItem (nome ,valore )
        self .col_fine =PulsanteColore (self ._stile ["col_fine"])
        self .check_numeri =QCheckBox ("Colora i numeri")
        self .col_numeri =PulsanteColore (self ._stile ["col_numeri"])
        fc .addRow (self .check_parole )
        fc .addRow ("Colore verde",self .col_verde )
        fc .addRow ("Parole verdi",self .testo_verdi )
        fc .addRow ("Colore rosso",self .col_rosso )
        fc .addRow ("Parole rosse",self .testo_rosse )
        fc .addRow ("Fine frase",self .combo_fine )
        fc .addRow ("Colore fine frase",self .col_fine )
        fc .addRow (self .check_numeri )
        fc .addRow ("Colore dei numeri",self .col_numeri )
        nota_colori =QLabel ("Scrivi le parole separate da una virgola: maiuscole e punteggiatura "
        "non contano.")
        nota_colori .setObjectName ("tenue")
        nota_colori .setWordWrap (True )
        fc .addRow (nota_colori )
        self .sez_colori =Sezione ("Colori delle parole",colori )
        layout .addWidget (self .sez_colori )
        altro =QWidget ()
        f2 =QFormLayout (altro )
        f2 .setContentsMargins (0 ,0 ,0 ,0 )
        f2 .setSpacing (8 )
        f2 .setRowWrapPolicy (QFormLayout .RowWrapPolicy .WrapLongRows )
        f2 .setLabelAlignment (Qt .AlignmentFlag .AlignLeft |Qt .AlignmentFlag .AlignVCenter )
        def gruppo (testo ):
            etichetta =QLabel (testo )
            etichetta .setObjectName ("tenue")
            etichetta .setStyleSheet ("font-weight: 600; padding-top: 8px;")
            return etichetta
        self .check_grassetto =QCheckBox ("Grassetto")
        self .check_corsivo =QCheckBox ("Corsivo")
        self .check_una_parola =QCheckBox ("Una parola alla volta")
        self .spin_rotazione =SliderValore (-15 ,15 ,suffisso ="°")
        self .check_riquadro =QCheckBox ("Riquadro sulla parola evidenziata")
        self .col_riquadro =PulsanteColore (self ._stile ["col_riquadro_parola"])
        self .check_sfondo =QCheckBox ("Sfondo dietro il testo")
        self .col_sfondo =PulsanteColore (self ._stile ["col_sfondo"])
        self .spin_opacita =SliderValore (0 ,100 ,passo =5 ,suffisso ="%")
        self .check_glow =QCheckBox ("Effetto bagliore")
        self .col_glow =PulsanteColore (self ._stile ["col_glow"])
        self .check_glow_testo =QCheckBox ("Il bagliore prende il colore della parola")
        self .spin_glow =SliderValore (0 ,100 ,passo =5 ,suffisso ="%")
        self .spin_glow_op =SliderValore (5 ,100 ,passo =5 ,suffisso ="%")
        self .combo_allineamento =QComboBox ()
        for nome ,valore in (("Centro","centro"),("Sinistra","sinistra"),("Destra","destra")):
            self .combo_allineamento .addItem (nome ,valore )
        self .spin_spessore =SliderValore (0 ,40 ,suffisso ="%")
        self .spin_ombra =SliderValore (0 ,20 ,suffisso ="%")
        self .spin_durata =SliderValore (80 ,1500 ,passo =20 ,suffisso ="ms",tasto =1 ,pagina =10 )
        self .combo_risoluzione =QComboBox ()
        for nome in RISOLUZIONI :
            self .combo_risoluzione .addItem (nome ,nome )
        self .spin_x =SliderValore (0 ,100 ,passo =0.1 ,decimali =1 ,suffisso ="%",tasto =5 ,pagina =50 )
        self .spin_y =SliderValore (0 ,100 ,passo =0.1 ,decimali =1 ,suffisso ="%",tasto =5 ,pagina =50 )
        f2 .addRow (gruppo ("Aspetto del testo"))
        f2 .addRow (self .check_grassetto )
        f2 .addRow (self .check_corsivo )
        f2 .addRow ("Allineamento",self .combo_allineamento )
        f2 .addRow (self .check_una_parola )
        f2 .addRow ("Inclinazione",self .spin_rotazione )
        f2 .addRow (gruppo ("Contorno e ombra"))
        f2 .addRow ("Spessore contorno",self .spin_spessore )
        f2 .addRow ("Ombra",self .spin_ombra )
        f2 .addRow (gruppo ("Bagliore (glow)"))
        f2 .addRow (self .check_glow )
        f2 .addRow (self .check_glow_testo )
        f2 .addRow ("Colore del bagliore",self .col_glow )
        f2 .addRow ("Intensita' del bagliore",self .spin_glow )
        f2 .addRow ("Opacita' del bagliore",self .spin_glow_op )
        f2 .addRow (gruppo ("Sfondo"))
        f2 .addRow (self .check_riquadro )
        f2 .addRow ("Colore del riquadro",self .col_riquadro )
        f2 .addRow (self .check_sfondo )
        f2 .addRow ("Colore dello sfondo",self .col_sfondo )
        f2 .addRow ("Opacita' dello sfondo",self .spin_opacita )
        f2 .addRow (gruppo ("Animazione"))
        f2 .addRow ("Durata animazione",self .spin_durata )
        f2 .addRow (gruppo ("Posizione e formato"))
        f2 .addRow ("Formato del video",self .combo_risoluzione )
        f2 .addRow ("Posizione orizzontale",self .spin_x )
        f2 .addRow ("Posizione verticale",self .spin_y )
        self .sez_altro =Sezione ("Altre opzioni",altro )
        layout .addWidget (self .sez_altro )
        ripristina =QPushButton ("Ripristina stile base")
        ripristina .clicked .connect (lambda _ =False :self .reimposta ())
        layout .addWidget (ripristina )
        layout .addStretch (1 )
        self ._scrivi_controlli ()
        self .combo_font .currentFontChanged .connect (self ._cambiato )
        self .slider_dim .valueChanged .connect (self ._cambiato )
        for combo in (self .combo_anim ,self .combo_allineamento ,self .combo_risoluzione ):
            combo .currentIndexChanged .connect (self ._cambiato )
        for casella in (self .check_maiuscolo ,self .check_karaoke ,self .check_grassetto ,
        self .check_parole ,self .check_numeri ,self .check_corsivo ,self .check_sfondo ,
        self .check_glow ,self .check_glow_testo ,
        self .check_una_parola ,self .check_riquadro ):
            casella .toggled .connect (self ._cambiato )
        self .spin_opacita .valueChanged .connect (self ._cambiato )
        self .spin_glow .valueChanged .connect (self ._cambiato )
        self .spin_glow_op .valueChanged .connect (self ._cambiato )
        self .combo_fine .currentIndexChanged .connect (self ._cambiato )
        self .testo_verdi .textEdited .connect (self ._cambiato )
        self .testo_rosse .textEdited .connect (self ._cambiato )
        for spin in (self .spin_spessore ,self .spin_ombra ,self .spin_durata ,self .spin_x ,self .spin_y ,
        self .spin_rotazione ):
            spin .valueChanged .connect (self ._cambiato )
        for w in contenuto .findChildren (QWidget ):
            if isinstance (w ,(QAbstractSlider ,QAbstractSpinBox ,_QComboBox )):
                w .installEventFilter (self )
        for colore in (self .col_testo ,self .col_contorno ,self .col_evid ,self .col_verde ,
        self .col_rosso ,self .col_fine ,self .col_numeri ,self .col_sfondo ,self .col_glow ,
        self .col_riquadro ):
            colore .clicked .connect (self ._cambiato )
    def eventFilter (self ,obj ,evento ):
        if (evento .type ()==QEvent .Type .Wheel and not obj .hasFocus ()
        and isinstance (obj ,(QAbstractSlider ,QAbstractSpinBox ,_QComboBox ))):
            QApplication .sendEvent (self ._area .verticalScrollBar (),evento )
            return True
        return super ().eventFilter (obj ,evento )
    def _scrivi_controlli (self ):
        s =self ._stile
        self ._blocco =True
        self .combo_font .setCurrentFont (QFont (str (s ["font"])))
        self .slider_dim .setValue (int (round (float (s ["dimensione"])*10 )))
        for pulsante ,chiave in ((self .col_testo ,"colore"),(self .col_contorno ,"contorno"),
        (self .col_evid ,"evidenzia")):
            pulsante .colore =str (s [chiave ])
            pulsante .aggiorna ()
        self .combo_anim .setCurrentIndex (max (0 ,self .combo_anim .findData (s .get ("animazione","nessuna"))))
        self .check_maiuscolo .setChecked (bool (s .get ("maiuscolo")))
        self .check_karaoke .setChecked (bool (s .get ("karaoke")))
        self .check_grassetto .setChecked (bool (s .get ("grassetto")))
        self .spin_spessore .setValue (int (s .get ("spessore",9 )))
        self .spin_ombra .setValue (int (s .get ("ombra",3 )))
        self .combo_allineamento .setCurrentIndex (
        max (0 ,self .combo_allineamento .findData (s .get ("allineamento","centro"))))
        self .spin_durata .setValue (int (s .get ("durata_animazione",240 )))
        self .combo_risoluzione .setCurrentIndex (
        max (0 ,self .combo_risoluzione .findData (s .get ("risoluzione"))))
        self .spin_x .setValue (float (s .get ("pos_x",50 )))
        self .spin_y .setValue (float (s .get ("pos_y",86 )))
        for pulsante ,chiave in ((self .col_verde ,"col_verde"),(self .col_rosso ,"col_rosso"),
        (self .col_fine ,"col_fine"),(self .col_numeri ,"col_numeri"),
        (self .col_sfondo ,"col_sfondo"),(self .col_glow ,"col_glow"),
        (self .col_riquadro ,"col_riquadro_parola")):
            pulsante .colore =str (s [chiave ])
            pulsante .aggiorna ()
        self .check_corsivo .setChecked (bool (s .get ("corsivo")))
        self .check_una_parola .setChecked (bool (s .get ("una_parola")))
        self .spin_rotazione .setValue (float (s .get ("rotazione",0 )or 0 ))
        self .check_riquadro .setChecked (bool (s .get ("riquadro_parola")))
        if s .get ("rotazione")or s .get ("una_parola")or s .get ("riquadro_parola"):
            self .sez_altro .bottone .setChecked (True )
        self .check_sfondo .setChecked (bool (s .get ("sfondo")))
        self .spin_opacita .setValue (int (s .get ("opacita_sfondo",70 )))
        self .check_glow .setChecked (bool (s .get ("glow")))
        self .check_glow_testo .setChecked (bool (s .get ("glow_come_testo")))
        self .spin_glow .setValue (int (s .get ("intensita_glow",50 )))
        self .spin_glow_op .setValue (int (s .get ("opacita_glow",100 )))
        if s .get ("glow"):
            self .sez_altro .bottone .setChecked (True )
        self .check_parole .setChecked (bool (s .get ("colora_parole")))
        self .check_numeri .setChecked (bool (s .get ("colora_numeri")))
        self .combo_fine .setCurrentIndex (max (0 ,self .combo_fine .findData (s .get ("colora_fine","nessuna"))))
        self .testo_verdi .setText (str (s .get ("parole_verdi","")))
        self .testo_rosse .setText (str (s .get ("parole_rosse","")))
        if s .get ("colora_parole")or s .get ("colora_numeri")or s .get ("colora_fine","nessuna")!="nessuna":
            self .sez_colori .bottone .setChecked (True )
        self ._blocco =False
        self ._aggiorna_dipendenze ()
        self ._aggiorna_preset_attivo ()
    def _leggi (self ):
        return dict (self ._stile ,**{
        "font":self .combo_font .currentFont ().family (),
        "dimensione":self .slider_dim .value ()/10 ,
        "colore":self .col_testo .colore ,
        "contorno":self .col_contorno .colore ,
        "evidenzia":self .col_evid .colore ,
        "animazione":self .combo_anim .currentData (),
        "maiuscolo":self .check_maiuscolo .isChecked (),
        "karaoke":self .check_karaoke .isChecked (),
        "grassetto":self .check_grassetto .isChecked (),
        "spessore":self .spin_spessore .value (),
        "ombra":self .spin_ombra .value (),
        "allineamento":self .combo_allineamento .currentData (),
        "durata_animazione":self .spin_durata .value (),
        "risoluzione":self .combo_risoluzione .currentData (),
        "pos_x":self .spin_x .value (),
        "pos_y":self .spin_y .value (),
        "colora_parole":self .check_parole .isChecked (),
        "colora_numeri":self .check_numeri .isChecked (),
        "colora_fine":self .combo_fine .currentData (),
        "col_verde":self .col_verde .colore ,"col_rosso":self .col_rosso .colore ,
        "col_fine":self .col_fine .colore ,"col_numeri":self .col_numeri .colore ,
        "parole_verdi":self .testo_verdi .text (),"parole_rosse":self .testo_rosse .text (),
        "corsivo":self .check_corsivo .isChecked (),
        "una_parola":self .check_una_parola .isChecked (),
        "rotazione":float (self .spin_rotazione .value ()),
        "riquadro_parola":self .check_riquadro .isChecked (),
        "col_riquadro_parola":self .col_riquadro .colore ,
        "sfondo":self .check_sfondo .isChecked (),
        "col_sfondo":self .col_sfondo .colore ,
        "opacita_sfondo":self .spin_opacita .value (),
        "glow":self .check_glow .isChecked (),
        "glow_come_testo":self .check_glow_testo .isChecked (),
        "col_glow":self .col_glow .colore ,
        "intensita_glow":self .spin_glow .value (),
        "opacita_glow":self .spin_glow_op .value (),
        })
    def _aggiorna_dipendenze (self ):
        self .etichetta_dim .setText (f"{self .slider_dim .value ()/10 :.1f}%")
        self .col_evid .setEnabled (self .check_karaoke .isChecked ())
        self .check_riquadro .setEnabled (self .check_karaoke .isChecked ()and not self .check_una_parola .isChecked ())
        self .col_riquadro .setEnabled (self .check_riquadro .isEnabled ()and self .check_riquadro .isChecked ())
        for w in (self .col_verde ,self .col_rosso ,self .testo_verdi ,self .testo_rosse ):
            w .setEnabled (self .check_parole .isChecked ())
        self .col_fine .setEnabled (self .combo_fine .currentData ()!="nessuna")
        self .col_numeri .setEnabled (self .check_numeri .isChecked ())
        riquadro =self .check_sfondo .isChecked ()
        self .col_sfondo .setEnabled (riquadro )
        self .spin_opacita .setEnabled (riquadro )
        for w in (self .col_contorno ,self .spin_spessore ,self .spin_ombra ,self .check_glow ):
            w .setEnabled (not riquadro )
        bagliore =self .check_glow .isChecked ()and not riquadro
        self .check_glow_testo .setEnabled (bagliore )
        self .col_glow .setEnabled (bagliore and not self .check_glow_testo .isChecked ())
        self .spin_glow .setEnabled (bagliore )
        self .spin_glow_op .setEnabled (bagliore )
        trovato =None
        if abs (self .spin_x .value ()-50 )<=1.5 :
            for bottone ,y in self .bottoni_pos :
                if abs (self .spin_y .value ()-y )<=2 :
                    trovato =bottone
        self .gruppo_pos .setExclusive (False )
        for bottone ,_ in self .bottoni_pos :
            bottone .setChecked (bottone is trovato )
        self .gruppo_pos .setExclusive (True )
    def _preset_attivo (self ):
        def uguali (a ,b ):
            if isinstance (a ,(int ,float ))and isinstance (b ,(int ,float ))and not isinstance (a ,bool )and not isinstance (b ,bool ):
                return abs (float (a )-float (b ))<1e-6
            return a ==b
        for nome ,preset ,_ in self ._bottoni_preset :
            if all (uguali (self ._stile .get (k ,STILE_ASS_BASE .get (k )),v )
            for k ,v in preset .items ()if k not in ("pos_x","pos_y")):
                return nome
        return None
    def _aggiorna_preset_attivo (self ):
        attivo =self ._preset_attivo ()
        for nome ,_ ,bottone in self ._bottoni_preset :
            bottone .setChecked (nome ==attivo )
        self .sez_preset .bottone .setText (
        " "+T ("Stili pronti")+" · "+(T (attivo )if attivo else T ("Personalizzato")))
    def _cambiato (self ,*argomenti ):
        if self ._blocco :
            return
        self ._stile =self ._leggi ()
        self ._aggiorna_dipendenze ()
        self ._aggiorna_preset_attivo ()
        self .stile_cambiato .emit (dict (self ._stile ))
    def _clic_posizione (self ,y ):
        self ._blocco =True
        self .spin_x .setValue (50.0 )
        self .spin_y .setValue (float (y ))
        self ._blocco =False
        self ._cambiato ()
    def stile (self ):
        return dict (self ._stile )
    def imposta_stile (self ,stile ):
        self ._stile =dict (STILE_ASS_BASE ,**(stile or {}))
        self ._scrivi_controlli ()
    def applica_preset (self ,preset ):
        self ._stile =dict (self ._stile ,**{**ACCESSORI_SPENTI ,**preset })
        self ._scrivi_controlli ()
        self .stile_cambiato .emit (dict (self ._stile ))
    def reimposta (self ):
        self ._stile =dict (STILE_ASS_BASE ,risoluzione =self ._stile .get ("risoluzione"))
        self ._scrivi_controlli ()
        self .stile_cambiato .emit (dict (self ._stile ))
    def imposta_posizione (self ,x ,y ):
        self ._blocco =True
        self .spin_x .setValue (float (x ))
        self .spin_y .setValue (float (y ))
        self ._blocco =False
        self ._stile ["pos_x"],self ._stile ["pos_y"]=float (x ),float (y )
        self ._aggiorna_dipendenze ()
        self .stile_cambiato .emit (dict (self ._stile ))
class VistaTimeline (QWidget ):
    posizione_richiesta =Signal (float )
    selezionato =Signal (int )
    modificato =Signal ()
    vista_cambiata =Signal ()
    tempo_cambiato =Signal (float )
    modifica_iniziata =Signal ()
    menu_richiesto =Signal (int ,object )
    GUTTER =92
    RIGHELLO =28
    DURATA_MIN =0.2
    PPS_MIN =0.02
    PPS_MAX =6000.0
    def __init__ (self ):
        super ().__init__ ()
        self .setMouseTracking (True )
        self .setFocusPolicy (Qt .FocusPolicy .StrongFocus )
        self .setMinimumHeight (150 )
        self .chiave =None
        self .nome =""
        self .blocchi =[]
        self .durata =0.0
        self .livelli =[]
        self .intervalli_voce =[]
        self .miniature =[]
        self ._scalate =(0 ,[])
        self .messaggio =""
        self .pps =100.0
        self .offset =0.0
        self .tempo =0.0
        self .selezione =-1
        self ._drag =None
        self ._adatta =False
        self ._adatta_tutto =False
        self .zoom_iniziale =0
        self ._zoom_utente =False
        self ._cache_sfondo =QPixmap ()
    def _invalida_sfondo (self ):
        self ._cache_sfondo =QPixmap ()
    def imposta_dati (self ,chiave ,blocchi ,durata ):
        durata =float (durata or 0.0 )
        nuovo =chiave !=self .chiave
        if nuovo :
            self .chiave =chiave
            self .nome =Path (chiave ).name if chiave else ""
            self .livelli ,self .miniature ,self ._scalate =[],[],(0 ,[])
            self .intervalli_voce =[]
            self .messaggio =""
            self .selezione =-1
            self .tempo =0.0
            self .offset =0.0
            self ._zoom_utente =False
            self ._adatta =True
        elif abs (durata -self .durata )>0.01 and not self ._zoom_utente :
            self ._adatta =True
        self .blocchi =blocchi
        self .durata =durata
        self ._applica_adatta ()
        self ._invalida_sfondo ()
        self .vista_cambiata .emit ()
        self .update ()
    def imposta_media (self ,livelli ,miniature ,messaggio =""):
        self .livelli =livelli
        self .miniature =miniature
        self ._scalate =(0 ,[])
        self .messaggio =messaggio
        self ._invalida_sfondo ()
        self .update ()
    def imposta_onda (self ,livelli ,messaggio =None ):
        self .livelli =livelli or []
        if messaggio is not None :
            self .messaggio =messaggio
        self ._invalida_sfondo ()
        self .update ()
    def imposta_attivita_voce (self ,intervalli ):
        puliti =[]
        for inizio ,fine in intervalli or []:
            try :
                inizio ,fine =float (inizio ),float (fine )
            except (TypeError ,ValueError ):
                continue
            if fine >inizio >=0 :
                puliti .append ((inizio ,fine ))
        puliti .sort ()
        self .intervalli_voce =puliti
        self ._invalida_sfondo ()
        self .update ()
    def imposta_messaggio (self ,messaggio ):
        self .messaggio =messaggio
        self ._invalida_sfondo ()
        self .update ()
    def imposta_tempo (self ,secondi ,segui =True ):
        self .tempo =max (0.0 ,secondi )
        vis =self .larghezza_visibile ()
        offset_precedente =self .offset
        if segui and self .durata >vis and not (self .offset <=self .tempo <=self .offset +vis *0.95 ):
            self .offset =self .tempo -vis *0.1
            self ._limita_offset ()
            if abs (self .offset -offset_precedente )>1e-6 :
                self ._invalida_sfondo ()
                self .vista_cambiata .emit ()
        self .tempo_cambiato .emit (self .tempo )
        self .update ()
    def imposta_selezione (self ,indice ,scorri =True ):
        self .selezione =indice
        self ._invalida_sfondo ()
        if scorri and 0 <=indice <len (self .blocchi ):
            inizio ,fine =self .blocchi [indice ][0 ],self .blocchi [indice ][1 ]
            vis =self .larghezza_visibile ()
            if inizio <self .offset or fine >self .offset +vis :
                self .offset =(inizio +fine )/2 -vis /2
                self ._limita_offset ()
                self .vista_cambiata .emit ()
        self .update ()
    def t2x (self ,t ):
        return self .GUTTER +(t -self .offset )*self .pps
    def x2t (self ,x ):
        return self .offset +(x -self .GUTTER )/self .pps
    def larghezza_visibile (self ):
        return max (0.001 ,(self .width ()-self .GUTTER )/self .pps )
    def _limita_offset (self ):
        self .offset =max (0.0 ,min (self .offset ,max (0.0 ,self .durata -self .larghezza_visibile ())))
    def _applica_adatta (self ):
        if self ._adatta and self .width ()>self .GUTTER +60 and self .durata >0 :
            visibile =self .durata
            if not self ._adatta_tutto and self .zoom_iniziale >0 :
                visibile =min (self .durata ,float (self .zoom_iniziale ))
            self .pps =max (self .PPS_MIN ,(self .width ()-self .GUTTER -24 )/visibile )
            self .offset =0.0
            self ._adatta =False
            self ._adatta_tutto =False
    def adatta (self ):
        self ._zoom_utente =False
        self ._adatta =True
        self ._adatta_tutto =True
        self ._applica_adatta ()
        self ._invalida_sfondo ()
        self .vista_cambiata .emit ()
        self .update ()
    def zoom (self ,fattore ,x =None ):
        if x is None :
            x =self .t2x (self .tempo )if self .GUTTER <=self .t2x (self .tempo )<=self .width ()else self .GUTTER +(self .width ()-self .GUTTER )/2
        t =self .x2t (x )
        self .pps =max (self .PPS_MIN ,min (self .PPS_MAX ,self .pps *fattore ))
        self .offset =t -(x -self .GUTTER )/self .pps
        self ._limita_offset ()
        self ._zoom_utente =True
        self ._invalida_sfondo ()
        self .vista_cambiata .emit ()
        self .update ()
    def scorri_a (self ,secondi ):
        self .offset =secondi
        self ._limita_offset ()
        self ._zoom_utente =True
        self ._invalida_sfondo ()
        self .vista_cambiata .emit ()
        self .update ()
    def resizeEvent (self ,evento ):
        if not self ._zoom_utente and self .durata >0 :
            self ._adatta =True
        self ._applica_adatta ()
        self ._limita_offset ()
        self ._invalida_sfondo ()
        self .vista_cambiata .emit ()
        super ().resizeEvent (evento )
    def _geometria (self ):
        disponibile =max (100 ,self .height ()-self .RIGHELLO -20 )
        h_sub =max (40 ,int (disponibile *0.32 ))
        h_video =max (30 ,int (disponibile *0.27 ))
        h_audio =max (30 ,disponibile -h_sub -h_video -8 )
        corsie ,y ={},self .RIGHELLO
        for nome ,altezza in (("sottotitoli",h_sub ),("video",h_video ),("audio",h_audio )):
            corsie [nome ]=QRect (0 ,y ,self .width (),altezza )
            y +=altezza +4
        return corsie
    def _disegna_sfondo (self ,p ):
        p .setRenderHint (QPainter .RenderHint .Antialiasing )
        pal =self .palette ()
        sfondo =pal .color (QPalette .ColorRole .Button )
        base =pal .color (QPalette .ColorRole .Base )
        testo =pal .color (QPalette .ColorRole .WindowText )
        tenue =pal .color (QPalette .ColorRole .PlaceholderText )
        accento =pal .color (QPalette .ColorRole .Highlight )
        p .fillRect (self .rect (),sfondo )
        if self .chiave is None :
            p .setPen (tenue )
            p .drawText (self .rect (),int (Qt .AlignmentFlag .AlignCenter ),
            T ("La timeline compare qui\n\nTrascrivi un video per vederla."))
            return
        corsie =self ._geometria ()
        p .fillRect (QRect (self .GUTTER ,corsie ["sottotitoli"].y (),
        self .width ()-self .GUTTER ,corsie ["sottotitoli"].height ()),base )
        p .fillRect (QRect (self .GUTTER ,corsie ["video"].y (),
        self .width ()-self .GUTTER ,corsie ["video"].height ()),QColor ("#2E1557"))
        p .fillRect (QRect (self .GUTTER ,corsie ["audio"].y (),
        self .width ()-self .GUTTER ,corsie ["audio"].height ()),QColor ("#063B2B"))
        p .save ()
        p .setClipRect (QRect (self .GUTTER ,0 ,self .width ()-self .GUTTER ,self .height ()))
        self ._disegna_righello (p ,tenue )
        self ._disegna_sottotitoli (p ,corsie ["sottotitoli"],accento )
        self ._disegna_video (p ,corsie ["video"],tenue )
        self ._disegna_audio (p ,corsie ["audio"],accento ,tenue )
        self ._disegna_guide (p ,accento )
        p .restore ()
        p .setPen (testo )
        font =p .font ()
        font .setBold (True )
        p .setFont (font )
        for nome ,etichetta in (("sottotitoli","Sottotitoli"),
        ("video","Video"),("audio","Audio")):
            r =corsie [nome ]
            p .drawText (QRect (12 ,r .y (),self .GUTTER -16 ,r .height ()),
            int (Qt .AlignmentFlag .AlignVCenter |Qt .AlignmentFlag .AlignLeft ),T (etichetta ))
    def paintEvent (self ,evento ):
        if self ._cache_sfondo .isNull ()or self ._cache_sfondo .size ()!=self .size ():
            self ._cache_sfondo =QPixmap (self .size ())
            self ._cache_sfondo .fill (self .palette ().color (QPalette .ColorRole .Button ))
            sfondo =QPainter (self ._cache_sfondo )
            self ._disegna_sfondo (sfondo )
            sfondo .end ()
        p =QPainter (self )
        p .drawPixmap (0 ,0 ,self ._cache_sfondo )
        if self .chiave is not None :
            p .save ()
            p .setClipRect (QRect (self .GUTTER ,0 ,self .width ()-self .GUTTER ,self .height ()))
            self ._disegna_cursore (p )
            p .restore ()
    def _disegna_righello (self ,p ,tenue ):
        passi =[0.01 ,0.02 ,0.05 ,0.1 ,0.2 ,0.5 ,1 ,2 ,5 ,10 ,15 ,30 ,60 ,120 ,300 ,600 ,1800 ,3600 ]
        passo =next ((s for s in passi if s *self .pps >=80 ),passi [-1 ])
        p .setPen (QPen (tenue ,1 ))
        k =int (self .offset //passo )
        while True :
            t =k *passo
            x =self .t2x (t )
            if x >self .width ():
                break
            if x >=self .GUTTER -40 :
                p .drawLine (int (x ),self .RIGHELLO -9 ,int (x ),self .RIGHELLO -1 )
                decimali =0 if passo >=1 else (1 if passo >=0.1 else 2 )
                p .drawText (int (x )+4 ,16 ,formatta_tc (t ,decimali ))
                if passo *self .pps >=100 :
                    for j in range (1 ,5 ):
                        xm =self .t2x (t +passo *j /5 )
                        p .drawLine (int (xm ),self .RIGHELLO -4 ,int (xm ),self .RIGHELLO -1 )
            k +=1
        p .drawLine (self .GUTTER ,self .RIGHELLO -1 ,self .width (),self .RIGHELLO -1 )
    def _disegna_sottotitoli (self ,p ,r ,accento ):
        fm =p .fontMetrics ()
        for i ,b in enumerate (self .blocchi ):
            x0 ,x1 =self .t2x (b [0 ]),self .t2x (b [1 ])
            if x1 <self .GUTTER or x0 >self .width ():
                continue
            rect =QRectF (x0 ,r .y ()+6 ,max (2.0 ,x1 -x0 -1 ),r .height ()-12 )
            if b [3 ]:
                colore =QColor (245 ,158 ,11 ,235 )
            else :
                colore =QColor (accento .red (),accento .green (),accento .blue (),215 )
            p .setPen (Qt .PenStyle .NoPen )
            p .setBrush (colore )
            p .drawRoundedRect (rect ,5 ,5 )
            if i ==self .selezione :
                p .setBrush (Qt .BrushStyle .NoBrush )
                p .setPen (QPen (QColor ("#ffffff"),2 ))
                p .drawRoundedRect (rect .adjusted (1 ,1 ,-1 ,-1 ),5 ,5 )
            if rect .width ()>24 :
                p .setPen (QColor ("#1a1a1a")if b [3 ]else QColor ("#ffffff"))
                if rect .height ()>=2.2 *fm .height ()and rect .width ()>60 :
                    p .save ()
                    p .setClipRect (rect .toRect (),Qt .ClipOperation .IntersectClip )
                    p .drawText (rect .adjusted (6 ,3 ,-4 ,-3 ),
                    int (Qt .AlignmentFlag .AlignTop |Qt .AlignmentFlag .AlignLeft
                    |Qt .TextFlag .TextWordWrap ),b [2 ])
                    p .restore ()
                else :
                    scritta =fm .elidedText (b [2 ],Qt .TextElideMode .ElideRight ,int (rect .width ()-10 ))
                    p .drawText (rect .adjusted (6 ,0 ,-4 ,0 ),
                    int (Qt .AlignmentFlag .AlignVCenter |Qt .AlignmentFlag .AlignLeft ),scritta )
    def _miniature_per (self ,altezza ):
        if self ._scalate [0 ]!=altezza :
            self ._scalate =(altezza ,[pm .scaledToHeight (altezza ,Qt .TransformationMode .SmoothTransformation )
            for _ ,pm in self .miniature ])
        return self ._scalate [1 ]
    def _disegna_video (self ,p ,r ,tenue ):
        x0 ,x1 =self .t2x (0 ),self .t2x (self .durata )
        rect =QRectF (x0 ,r .y ()+5 ,max (2.0 ,x1 -x0 ),max (2.0 ,r .height ()-10 ))
        p .setPen (Qt .PenStyle .NoPen )
        p .setBrush (QColor ("#7C3AED"))
        p .drawRoundedRect (rect ,6 ,6 )
        p .setBrush (QColor ("#C4B5FD"))
        for x in range (max (int (rect .left ())+8 ,self .GUTTER +4 ),min (int (rect .right ())-4 ,self .width ()),22 ):
            p .drawRoundedRect (QRectF (x ,rect .top ()+3 ,9 ,3 ),1.5 ,1.5 )
            p .drawRoundedRect (QRectF (x ,rect .bottom ()-6 ,9 ,3 ),1.5 ,1.5 )
        sx =max (rect .left (),float (self .GUTTER ))+8
        scritta =p .fontMetrics ().elidedText (self .nome ,Qt .TextElideMode .ElideMiddle ,220 )
        riquadro =QRectF (sx -4 ,rect .center ().y ()-10 ,
        p .fontMetrics ().horizontalAdvance (scritta )+12 ,20 )
        p .setPen (Qt .PenStyle .NoPen )
        p .setBrush (QColor (35 ,10 ,70 ,185 ))
        p .drawRoundedRect (riquadro ,4 ,4 )
        p .setPen (QColor ("#FFFFFF"))
        p .drawText (riquadro ,int (Qt .AlignmentFlag .AlignCenter ),scritta )
    def _disegna_audio (self ,p ,r ,accento ,tenue ):
        x0 ,x1 =self .t2x (0 ),self .t2x (self .durata )
        rect =QRectF (x0 ,r .y ()+5 ,max (2.0 ,x1 -x0 ),max (2.0 ,r .height ()-10 ))
        p .setPen (Qt .PenStyle .NoPen )
        p .setBrush (QColor ("#063B2B"))
        p .drawRoundedRect (rect ,6 ,6 )
        if self .livelli :
            centro =rect .center ().y ()
            ampiezza =rect .height ()/2 -3
            p .setPen (QPen (QColor (74 ,222 ,128 ,220 ),1 ))
            for x in range (int (max (rect .left (),self .GUTTER )),int (min (rect .right (),self .width ()))):
                v =valore_picco (self .livelli ,self .x2t (x ),self .x2t (x +1 ),100 )
                h =max (0.5 ,v *ampiezza )
                p .drawLine (x ,int (centro -h ),x ,int (centro +h ))
        else :
            p .setPen (QColor ("#BBF7D0"))
            p .drawText (rect ,int (Qt .AlignmentFlag .AlignCenter ),T (self .messaggio or "Audio in preparazione…"))
    def _disegna_guide (self ,p ,accento ):
        if not (0 <=self .selezione <len (self .blocchi )):
            return
        b =self .blocchi [self .selezione ]
        for t in (b [0 ],b [1 ]):
            x =self .t2x (t )
            if self .GUTTER <=x <=self .width ():
                p .setPen (QPen (QColor (0 ,0 ,0 ,150 ),3 ))
                p .drawLine (int (x ),self .RIGHELLO ,int (x ),self .height ())
                p .setPen (QPen (QColor (255 ,255 ,255 ,230 ),1 ,Qt .PenStyle .DashLine ))
                p .drawLine (int (x ),self .RIGHELLO ,int (x ),self .height ())
    def _disegna_cursore (self ,p ):
        x =self .t2x (self .tempo )
        if self .GUTTER <=x <=self .width ():
            p .setPen (QPen (QColor ("#ef4444"),2 ))
            p .drawLine (int (x ),0 ,int (x ),self .height ())
            p .setPen (Qt .PenStyle .NoPen )
            p .setBrush (QColor ("#ef4444"))
            p .drawPolygon (QPolygonF ([QPointF (x -6 ,0 ),QPointF (x +6 ,0 ),QPointF (x ,10 )]))
    def _trova_blocco (self ,x ):
        migliore =None
        for i ,b in enumerate (self .blocchi ):
            x0 ,x1 =self .t2x (b [0 ]),self .t2x (b [1 ])
            if not (x0 -3 <=x <=x1 +3 ):
                continue
            if x1 -x0 >=14 and abs (x -x0 )<=5 :
                modo ,distanza ="sx",abs (x -x0 )
            elif x1 -x0 >=14 and abs (x -x1 )<=5 :
                modo ,distanza ="dx",abs (x -x1 )
            else :
                modo ,distanza ="sposta",6
            if migliore is None or distanza <=migliore [2 ]:
                migliore =(i ,modo ,distanza )
        return (migliore [0 ],migliore [1 ])if migliore else (-1 ,"")
    def _in_riga_sottotitoli (self ,y ):
        r =self ._geometria ()["sottotitoli"]
        return r .top ()<=y <=r .bottom ()
    def _cerca (self ,x ):
        t =max (0.0 ,min (self .x2t (x ),self .durata ))if self .durata >0 else max (0.0 ,self .x2t (x ))
        self .tempo =t
        self .posizione_richiesta .emit (t )
        self .tempo_cambiato .emit (t )
    def mousePressEvent (self ,e ):
        if e .button ()!=Qt .MouseButton .LeftButton or self .chiave is None :
            return
        x ,y =e .position ().x (),e .position ().y ()
        self .setFocus ()
        if x <self .GUTTER :
            return
        if self ._in_riga_sottotitoli (y ):
            i ,modo =self ._trova_blocco (x )
            if i >=0 :
                self .selezione =i
                self .selezionato .emit (i )
                b =self .blocchi [i ]
                self ._drag ={"i":i ,"modo":modo ,"x0":x ,"inizio":b [0 ],"fine":b [1 ],"mosso":False }
                self .update ()
                return
            self .selezione =-1
            self .selezionato .emit (-1 )
        self ._drag ={"modo":"cerca"}
        self ._cerca (x )
        self .update ()
    def mouseMoveEvent (self ,e ):
        x ,y =e .position ().x (),e .position ().y ()
        d =self ._drag
        if d is None :
            if x >=self .GUTTER and self ._in_riga_sottotitoli (y ):
                i ,modo =self ._trova_blocco (x )
                forma ={"sx":Qt .CursorShape .SizeHorCursor ,"dx":Qt .CursorShape .SizeHorCursor ,
                "sposta":Qt .CursorShape .OpenHandCursor }.get (modo )
                if forma is not None :
                    self .setCursor (forma )
                    return
            self .unsetCursor ()
            return
        if d ["modo"]=="cerca":
            self ._cerca (x )
            self .update ()
            return
        if abs (x -d ["x0"])>3 :
            d ["mosso"]=True
        if not d ["mosso"]:
            return
        if not d .get ("notificato"):
            d ["notificato"]=True
            self .modifica_iniziata .emit ()
        i =d ["i"]
        b =self .blocchi [i ]
        dt =(x -d ["x0"])/self .pps
        prec_fine =self .blocchi [i -1 ][1 ]if i >0 else 0.0
        succ_inizio =self .blocchi [i +1 ][0 ]if i +1 <len (self .blocchi )else (self .durata if self .durata >0 else float ("inf"))
        soglia =6 /self .pps
        def aggancia (valore ):
            for c in (self .tempo ,prec_fine ,succ_inizio ):
                if abs (valore -c )<=soglia :
                    return c
            return valore
        if d ["modo"]=="sposta":
            lunghezza =d ["fine"]-d ["inizio"]
            nuovo =d ["inizio"]+dt
            agganciato =aggancia (nuovo )
            if agganciato !=nuovo :
                nuovo =agganciato
            else :
                fine_agganciata =aggancia (nuovo +lunghezza )
                if fine_agganciata !=nuovo +lunghezza :
                    nuovo =fine_agganciata -lunghezza
            nuovo =max (prec_fine ,min (nuovo ,succ_inizio -lunghezza ))
            b [0 ],b [1 ]=nuovo ,nuovo +lunghezza
        elif d ["modo"]=="sx":
            b [0 ]=max (prec_fine ,min (aggancia (d ["inizio"]+dt ),b [1 ]-self .DURATA_MIN ))
        else :
            b [1 ]=max (b [0 ]+self .DURATA_MIN ,min (aggancia (d ["fine"]+dt ),succ_inizio ))
        self ._invalida_sfondo ()
        self .update ()
    def mouseReleaseEvent (self ,e ):
        d ,self ._drag =self ._drag ,None
        if d is None or d ["modo"]=="cerca":
            return
        if d ["mosso"]:
            self ._invalida_sfondo ()
            self .modificato .emit ()
        else :
            inizio =self .blocchi [d ["i"]][0 ]
            self .tempo =inizio
            self .posizione_richiesta .emit (inizio )
            self .tempo_cambiato .emit (inizio )
        self .update ()
    def contextMenuEvent (self ,e ):
        if self .chiave is not None :
            x ,y =e .pos ().x (),e .pos ().y ()
            if x >=self .GUTTER and self ._in_riga_sottotitoli (y ):
                i ,_ =self ._trova_blocco (x )
                if i >=0 :
                    self .menu_richiesto .emit (i ,e .globalPos ())
                    e .accept ()
                    return
        super ().contextMenuEvent (e )
    def keyPressEvent (self ,e ):
        if self .chiave is None :
            return super ().keyPressEvent (e )
        mod =e .modifiers ()
        passo =1.0 if mod &Qt .KeyboardModifier .ShiftModifier else 0.01 if mod &Qt .KeyboardModifier .ControlModifier else 0.1
        nuovo =None
        if e .key ()==Qt .Key .Key_Left :
            nuovo =self .tempo -passo
        elif e .key ()==Qt .Key .Key_Right :
            nuovo =self .tempo +passo
        elif e .key ()==Qt .Key .Key_Home :
            nuovo =0.0
        elif e .key ()==Qt .Key .Key_End :
            nuovo =self .durata
        if nuovo is None :
            return super ().keyPressEvent (e )
        nuovo =max (0.0 ,min (nuovo ,self .durata ))if self .durata >0 else max (0.0 ,nuovo )
        self .imposta_tempo (nuovo )
        self .posizione_richiesta .emit (nuovo )
    def wheelEvent (self ,e ):
        delta =e .angleDelta ().y ()or e .angleDelta ().x ()
        if e .modifiers ()&Qt .KeyboardModifier .ControlModifier :
            self .zoom (1.25 **(delta /120 ),e .position ().x ())
        else :
            self .scorri_a (self .offset -(delta /120 )*80 /self .pps )
class Finestra (QMainWindow ):
    def __init__ (self ):
        super ().__init__ ()
        self .setWindowTitle (NOME_APP )
        self .resize (1100 ,820 )
        self .setAcceptDrops (True )
        self .impostazioni =QSettings (NOME_APP ,"App")
        self .lavoro =None
        self .coda =[]
        self .selezionati =[]
        self .trascrizioni =[]
        self ._popolando =False
        self ._sync =False
        self ._riga_attiva =-1
        self .lavori =[]
        self ._cache_timeline ={}
        self ._durate_video ={}
        self ._timeline_in_corso =set ()
        self ._ultimo_update_canvas =0.0
        self ._aggiornando_stile =False
        self ._sync_scroll =False
        self ._esporta_attivo =False
        self ._storico ={}
        self ._appunti_tl =None
        self .tl_segui =True
        self .tema_scelto ="sistema"
        self .font_tempi =QFont ("Consolas")
        self .font_tempi .setStyleHint (QFont .StyleHint .Monospace )
        self ._sistema_scuro_iniziale =(
        QApplication .palette ().color (QPalette .ColorRole .Window ).lightness ()<128 )
        self .lingua_scelta =str (self .impostazioni .value ("lingua_ui","it"))
        if self .lingua_scelta not in ("it","en","sistema"):
            self .lingua_scelta ="it"
        imposta_lingua (risolvi_lingua (self .lingua_scelta ))
        self .setWindowTitle (NOME_APP )
        self .anteprima =Anteprima ()
        self .anteprima .posizione .connect (self .su_posizione_video )
        self .anteprima .durata_cambiata .connect (self .durata_video_cambiata )
        self .anteprima .in_riproduzione .connect (self .su_riproduzione )
        self .costruisci_interfaccia ()
        scelta =self .impostazioni .value ("tema","sistema")
        if scelta not in self .azioni_tema :
            scelta ="sistema"
        self .azioni_tema [scelta ].setChecked (True )
        self .imposta_tema (scelta )
        stile =QApplication .instance ().styleHints ()
        if hasattr (stile ,"colorSchemeChanged"):
            stile .colorSchemeChanged .connect (self .schema_sistema_cambiato )
        self .aggiorna_pulsante ()
        self .mostra ()
    def crea_menu (self ):
        barra =self .menuBar ()
        menu_file =barra .addMenu (T ("&File"))
        aggiungi =QAction ("Aggiungi file...",self )
        aggiungi .setShortcut ("Ctrl+O")
        aggiungi .triggered .connect (self .scegli_file )
        menu_file .addAction (aggiungi )
        cartella =QAction ("Aggiungi cartella...",self )
        cartella .triggered .connect (self .aggiungi_cartella )
        menu_file .addAction (cartella )
        menu_file .addSeparator ()
        apri =QAction ("Apri progetto...",self )
        apri .triggered .connect (self .apri_progetto )
        menu_file .addAction (apri )
        salva =QAction ("Salva progetto...",self )
        salva .setShortcut ("Ctrl+S")
        salva .triggered .connect (self .salva_progetto )
        menu_file .addAction (salva )
        menu_file .addSeparator ()
        esci =QAction ("Esci",self )
        esci .triggered .connect (self .close )
        menu_file .addAction (esci )
        menu_lunghezza =barra .addMenu (T ("&Lunghezza"))
        preset =[
        ("Frasi intere","frase",0 ),
        ("1 parola alla volta","parole",1 ),
        ("2 parole","parole",2 ),
        ("3 parole (stile Shorts)","parole",3 ),
        ("5 parole","parole",5 ),
        ("Max 20 caratteri","caratteri",20 ),
        ("Max 32 caratteri","caratteri",32 ),
        ("Max 42 caratteri (classico)","caratteri",42 ),
        ]
        for nome ,modo ,limite in preset :
            azione =QAction (nome ,self )
            azione .triggered .connect (
            lambda _ =False ,m =modo ,l =limite :self .imposta_lunghezza (m ,l ))
            menu_lunghezza .addAction (azione )
        menu_punt =barra .addMenu (T ("&Punteggiatura"))
        for nome ,preset in (("Tieni tutta la punteggiatura","tutto"),
        ("Solo ? e !  (stile Shorts)","shorts"),
        ("Togli tutta la punteggiatura","niente"),
        ("Togli . , ; : a fine sottotitolo","fine")):
            azione =QAction (nome ,self )
            azione .triggered .connect (lambda _ =False ,p =preset :self .imposta_punteggiatura (p ))
            menu_punt .addAction (azione )
        menu_strumenti =barra .addMenu (T ("&Strumenti"))
        for testo ,funzione ,scorciatoia in (
        ("Glossario delle correzioni...",self .modifica_glossario ,None ),
        ("Applica il glossario alla trascrizione aperta",self .applica_glossario_aperta ,None ),
        ("Trova e sostituisci...",self .trova_sostituisci ,"Ctrl+H"),
        ("Rileva silenzi...",self .rileva_silenzi_aperta ,None )):
            azione =QAction (testo ,self )
            if scorciatoia :
                azione .setShortcut (scorciatoia )
            azione .triggered .connect (lambda _ =False ,f =funzione :f ())
            menu_strumenti .addAction (azione )
        menu_tema =barra .addMenu (T ("&Tema"))
        gruppo =QActionGroup (self )
        gruppo .setExclusive (True )
        self .azioni_tema ={}
        for chiave ,nome in (("chiaro","Chiaro"),("scuro","Scuro"),
        ("sistema","Di sistema")):
            azione =QAction (nome ,self )
            azione .setCheckable (True )
            azione .triggered .connect (lambda _ =False ,k =chiave :self .imposta_tema (k ))
            gruppo .addAction (azione )
            menu_tema .addAction (azione )
            self .azioni_tema [chiave ]=azione
    def sistema_e_scuro (self ):
        stile =QApplication .instance ().styleHints ()
        if hasattr (stile ,"colorScheme"):
            schema =stile .colorScheme ()
            if schema ==Qt .ColorScheme .Dark :
                return True
            if schema ==Qt .ColorScheme .Light :
                return False
        return self ._sistema_scuro_iniziale
    def imposta_tema (self ,scelta ):
        self .tema_scelto =scelta
        self .impostazioni .setValue ("tema",scelta )
        scuro =self .sistema_e_scuro ()if scelta =="sistema"else (scelta =="scuro")
        colori =COLORI_SCURO if scuro else COLORI_CHIARO
        app =QApplication .instance ()
        app .setStyle ("Fusion")
        app .setPalette (crea_palette (colori ))
        self .setStyleSheet (crea_stylesheet (colori ))
        if hasattr (self ,"combo_tema_ui"):
            self .combo_tema_ui .blockSignals (True )
            self .combo_tema_ui .setCurrentIndex (self .combo_tema_ui .findData (scelta ))
            self .combo_tema_ui .blockSignals (False )
        if scelta in self .azioni_tema :
            self .azioni_tema [scelta ].setChecked (True )
    def schema_sistema_cambiato (self ,*argomenti ):
        if self .tema_scelto =="sistema":
            self .imposta_tema ("sistema")
    def crea_pannello_sinistro (self ):
        esterno =QWidget ()
        esterno .setMinimumWidth (300 )
        esterno_layout =QVBoxLayout (esterno )
        esterno_layout .setContentsMargins (0 ,0 ,0 ,0 )
        esterno_layout .setSpacing (12 )
        pannello =QWidget ()
        layout =QVBoxLayout (pannello )
        layout .setContentsMargins (0 ,0 ,0 ,0 )
        layout .setSpacing (12 )
        area =QScrollArea ()
        area .setWidgetResizable (True )
        area .setFrameShape (QFrame .Shape .NoFrame )
        area .setHorizontalScrollBarPolicy (Qt .ScrollBarPolicy .ScrollBarAlwaysOff )
        area .setWidget (pannello )
        esterno_layout .addWidget (area ,1 )
        card ,c =crea_card ("1 · Scegli i file")
        self .zona_drop =QLabel ("Trascina qui i tuoi video o audio")
        self .zona_drop .setObjectName ("zonaDrop")
        self .zona_drop .setAlignment (Qt .AlignmentFlag .AlignCenter )
        self .zona_drop .setMinimumHeight (70 )
        c .addWidget (self .zona_drop )
        riga =QHBoxLayout ()
        bottone_scegli =QPushButton ("Scegli file...")
        bottone_scegli .clicked .connect (self .scegli_file )
        self .bottone_svuota =QPushButton ("Svuota")
        self .bottone_svuota .clicked .connect (self .svuota_selezione )
        riga .addWidget (bottone_scegli ,1 )
        riga .addWidget (self .bottone_svuota )
        c .addLayout (riga )
        self .lista_file =QListWidget ()
        self .lista_file .setMaximumHeight (72 )
        c .addWidget (self .lista_file )
        layout .addWidget (card )
        card ,c =crea_card ("2 · Opzioni")
        form =QFormLayout ()
        form .setLabelAlignment (Qt .AlignmentFlag .AlignLeft )
        self .combo_modello =QComboBox ()
        for testo ,valore in MODELLI :
            self .combo_modello .addItem (testo ,valore )
        self .combo_modello .setCurrentIndex (self .combo_modello .findData ("large-v3"))
        self .combo_lingua =QComboBox ()
        self .combo_lingua .addItem ("Automatica",None )
        for nome ,codice in LINGUE .items ():
            self .combo_lingua .addItem (nome ,codice )
        self .campo_vocabolario =QLineEdit ()
        self .campo_vocabolario .setPlaceholderText ("nomi, giochi, nickname (opzionale)")
        self .check_traduci =QCheckBox ("Traduci i sottotitoli")
        self .check_traduci .toggled .connect (self .aggiorna_traduzione )
        self .combo_dest =QComboBox ()
        for nome ,codice in LINGUE .items ():
            self .combo_dest .addItem (nome ,codice )
        self .combo_dest .setCurrentIndex (self .combo_dest .findData ("en"))
        self .combo_dest .setEnabled (False )
        for combo in (self .combo_modello ,self .combo_lingua ,self .combo_dest ):
            combo .setSizeAdjustPolicy (QComboBox .SizeAdjustPolicy .AdjustToMinimumContentsLengthWithIcon )
            combo .setMinimumContentsLength (12 )
        form .addRow ("Modello",self .combo_modello )
        form .addRow ("Lingua audio",self .combo_lingua )
        form .addRow ("Parole speciali",self .campo_vocabolario )
        form .addRow (self .check_traduci )
        form .addRow ("Traduci in",self .combo_dest )
        c .addLayout (form )
        layout .addWidget (card )
        card ,c =crea_card ("3 · Formato dei sottotitoli")
        riga =QHBoxLayout ()
        self .combo_modo =QComboBox ()
        self .combo_modo .addItem ("Frasi intere","frase")
        self .combo_modo .addItem ("Massimo di parole","parole")
        self .combo_modo .addItem ("Massimo di caratteri","caratteri")
        self .spin_limite =QSpinBox ()
        self .spin_limite .setMinimumWidth (130 )
        riga .addWidget (self .combo_modo ,1 )
        riga .addWidget (self .spin_limite )
        c .addLayout (riga )
        contenuto_punt =QWidget ()
        griglia =QGridLayout (contenuto_punt )
        griglia .setContentsMargins (0 ,6 ,0 ,0 )
        spiegazione =QLabel ("Spunta quello che vuoi tenere: il resto viene tolto.")
        spiegazione .setObjectName ("tenue")
        spiegazione .setWordWrap (True )
        griglia .addWidget (spiegazione ,0 ,0 ,1 ,2 )
        self .check_punt ={}
        for n ,(chiave ,nome )in enumerate (PUNTEGGIATURA ):
            casella =QCheckBox (nome )
            griglia .addWidget (casella ,1 +n //2 ,n %2 )
            self .check_punt [chiave ]=casella
        self .check_fine_riga =QCheckBox ("Togli . , ; : a fine sottotitolo")
        griglia .addWidget (self .check_fine_riga ,1 +(len (PUNTEGGIATURA )+1 )//2 ,0 ,1 ,2 )
        self .carica_punteggiatura ()
        for casella in list (self .check_punt .values ())+[self .check_fine_riga ]:
            casella .toggled .connect (self .punteggiatura_cambiata )
        c .addWidget (Sezione ("Punteggiatura",contenuto_punt ))
        nota =QLabel ("Vale per i nuovi file. Per una trascrizione gia' fatta, premi Applica.")
        nota .setObjectName ("tenue")
        nota .setWordWrap (True )
        c .addWidget (nota )
        self .bottone_applica =QPushButton ("Applica alla trascrizione aperta")
        self .bottone_applica .setEnabled (False )
        self .bottone_applica .clicked .connect (self .applica_lunghezza )
        c .addWidget (self .bottone_applica )
        self ._limiti ={"parole":3 ,"caratteri":42 }
        self ._modo_prec =None
        self .combo_modo .setCurrentIndex (1 )
        self .cambia_modo ()
        self .combo_modo .currentIndexChanged .connect (self .cambia_modo )
        layout .addWidget (card )
        contenuto =QWidget ()
        form =QFormLayout (contenuto )
        form .setContentsMargins (0 ,6 ,0 ,0 )
        self .combo_motore =QComboBox ()
        for testo ,valore in MOTORI :
            self .combo_motore .addItem (testo ,valore )
        self .combo_motore .setSizeAdjustPolicy (QComboBox .SizeAdjustPolicy .AdjustToMinimumContentsLengthWithIcon )
        self .combo_motore .setMinimumContentsLength (12 )
        self .combo_motore .setToolTip (T (
        "Faster-whisper: veloce e leggero (consigliato). Whisperx: allinea ogni parola con un secondo modello per tempi piu' precisi "
        "(utile per karaoke e parola singola), ma e' piu' pesante e scarica un modello per lingua la prima volta."))
        self .check_gpu =QCheckBox ("Usa GPU NVIDIA (molto piu' veloce)")
        self .check_gpu .setChecked (True )
        self .log =QTextEdit ()
        self .log .setReadOnly (True )
        self .log .setFixedHeight (90 )
        self .check_voce =QCheckBox ("Isola la voce (Demucs)")
        self .check_voce .setToolTip ("Toglie musica ed effetti del gioco prima di trascrivere: "
        "piu' lento, ma aiuta molto la precisione")
        form .addRow ("Motore",self .combo_motore )
        form .addRow (self .check_voce )
        form .addRow (self .check_gpu )
        form .addRow (QLabel ("Registro"))
        form .addRow (self .log )
        card ,c =crea_card ()
        c .addWidget (Sezione ("Impostazioni avanzate",contenuto ))
        layout .addWidget (card )
        layout .addStretch (1 )
        self .bottone_trascrivi =QPushButton ("Trascrivi")
        self .bottone_trascrivi .setObjectName ("primario")
        self .bottone_trascrivi .setCursor (Qt .CursorShape .PointingHandCursor )
        self .bottone_trascrivi .clicked .connect (self .avvia )
        self .barra =QProgressBar ()
        self .barra .setTextVisible (False )
        self .barra .setFixedHeight (8 )
        self .barra .setRange (0 ,100 )
        self .stato =QLabel ("Aggiungi un file per iniziare")
        self .stato .setObjectName ("stato")
        self .stato .setWordWrap (True )
        esterno_layout .addWidget (self .bottone_trascrivi )
        esterno_layout .addWidget (self .barra )
        esterno_layout .addWidget (self .stato )
        self .aggiorna_selezione ()
        return esterno
    def crea_pannello_destro (self ):
        card ,c =crea_card ()
        self .combo_trascrizioni =QComboBox ()
        self .combo_trascrizioni .setMinimumWidth (90 )
        self .combo_trascrizioni .setSizeAdjustPolicy (
        QComboBox .SizeAdjustPolicy .AdjustToMinimumContentsLengthWithIcon )
        self .combo_trascrizioni .setMinimumContentsLength (12 )
        self .combo_trascrizioni .currentIndexChanged .connect (self .cambia_trascrizione )
        self .btn_orig =QPushButton ("Originale")
        self .btn_trad =QPushButton ("Traduzione")
        for b in (self .btn_orig ,self .btn_trad ):
            b .setCheckable (True )
            b .setAutoExclusive (True )
            b .clicked .connect (self .mostra )
        self .btn_orig .setChecked (True )
        self .combo_trascrizioni .setMinimumContentsLength (8 )
        versione =QHBoxLayout ()
        versione .addWidget (self .combo_trascrizioni ,1 )
        versione .addWidget (self .btn_orig )
        versione .addWidget (self .btn_trad )
        c .addLayout (versione )
        contenitore =QWidget ()
        contenitore .setStyleSheet ("QPushButton { padding: 3px 6px; }")
        griglia =QGridLayout (contenitore )
        griglia .setContentsMargins (0 ,0 ,0 ,0 )
        griglia .setSpacing (4 )
        self ._bottoni_modifica =[]
        voci =(
        ("Annulla",self .tl_annulla ,"Annulla l'ultima modifica (Ctrl+Z)"),
        ("Ripeti",self .tl_ripeti ,"Ripeti la modifica annullata (Ctrl+Y)"),
        ("Copia",self .tl_copia ,"Copia il sottotitolo scelto (Ctrl+C)"),
        ("Incolla",self .tl_incolla ,"Incolla al cursore della timeline (Ctrl+V)"),
        ("Trova",self .trova_sostituisci ,"Trova e sostituisci (Ctrl+H)"),
        ("Dividi",self .tl_dividi ,"Dividi il sottotitolo scelto a meta' (Ctrl+K)"),
        ("Unisci",self .tl_unisci ,"Unisci il sottotitolo scelto con il successivo (Ctrl+J)"),
        ("Elimina",self .tl_elimina_scelto ,"Elimina il sottotitolo scelto (Canc)"),
        )
        for k ,(nome ,funzione ,suggerimento )in enumerate (voci ):
            b =QPushButton (nome )
            b .setToolTip (T (suggerimento ))
            b .setFocusPolicy (Qt .FocusPolicy .NoFocus )
            b .clicked .connect (lambda _ =False ,f =funzione :f ())
            self ._bottoni_modifica .append (b )
            griglia .addWidget (b ,k //5 ,k %5 )
        self .bottone_dubbi =QPushButton ("Dubbi")
        self .bottone_dubbi .setToolTip (T ("Salta alla prossima riga da controllare"))
        self .bottone_dubbi .setFocusPolicy (Qt .FocusPolicy .NoFocus )
        self .bottone_dubbi .clicked .connect (self .prossima_dubbia )
        griglia .addWidget (self .bottone_dubbi ,1 ,3 ,1 ,2 )
        c .addWidget (contenitore )
        self .pagine =QStackedWidget ()
        vuoto =QLabel ("I sottotitoli compariranno qui\n\n"
        "Aggiungi un video nella scheda File e premi Trascrivi")
        vuoto .setObjectName ("tenue")
        vuoto .setAlignment (Qt .AlignmentFlag .AlignCenter )
        vuoto .setWordWrap (True )
        self .pagine .addWidget (vuoto )
        self .tabella =QTableWidget (0 ,3 )
        self .tabella .setHorizontalHeaderLabels (["Inizio","Fine","Testo"])
        self .tabella .verticalHeader ().setVisible (False )
        self .tabella .setAlternatingRowColors (True )
        self .tabella .setShowGrid (False )
        self .tabella .setWordWrap (True )
        intestazione =self .tabella .horizontalHeader ()
        intestazione .setDefaultAlignment (Qt .AlignmentFlag .AlignLeft |Qt .AlignmentFlag .AlignVCenter )
        self .tabella .setFont (self .tabella .font ())
        intestazione .setSectionResizeMode (0 ,QHeaderView .ResizeMode .ResizeToContents )
        intestazione .setSectionResizeMode (1 ,QHeaderView .ResizeMode .ResizeToContents )
        intestazione .setSectionResizeMode (2 ,QHeaderView .ResizeMode .Stretch )
        self .tabella .itemChanged .connect (self .testo_modificato )
        self .tabella .currentCellChanged .connect (self .riga_selezionata )
        self .tabella .setContextMenuPolicy (Qt .ContextMenuPolicy .CustomContextMenu )
        self .tabella .customContextMenuRequested .connect (self .menu_tabella )
        self .pagine .addWidget (self .tabella )
        c .addWidget (self .pagine ,1 )
        self .info =QLabel ("")
        self .info .setObjectName ("tenue")
        self .info .setWordWrap (True )
        c .addWidget (self .info )
        piede =QHBoxLayout ()
        self .bottone_copia =QPushButton ("Copia testo")
        self .bottone_copia .clicked .connect (self .copia_testo )
        self .bottone_esporta_srt =QPushButton ("Esporta SRT")
        self .bottone_esporta_srt .setToolTip (T ("Salva i sottotitoli in un file .srt (scegli dove)"))
        self .bottone_esporta_srt .clicked .connect (lambda _ =False :self .esporta_srt ())
        self .bottone_esporta =QPushButton ("Esporta")
        menu_esporta =QMenu (self .bottone_esporta )
        azione_srt =QAction ("Sottotitoli (.srt)...",self )
        azione_srt .triggered .connect (self .esporta_srt )
        azione_txt =QAction ("Solo testo (.txt)...",self )
        azione_txt .triggered .connect (self .esporta_testo )
        azione_ass =QAction ("Sottotitoli stilizzati (.ass)...",self )
        azione_ass .triggered .connect (self .esporta_ass )
        azione_video =QAction ("Video con sottotitoli (.mp4)...",self )
        azione_video .triggered .connect (self .esporta_video )
        menu_esporta .addAction (azione_srt )
        menu_esporta .addAction (azione_ass )
        menu_esporta .addAction (azione_txt )
        menu_esporta .addSeparator ()
        menu_esporta .addAction (azione_video )
        self .bottone_esporta .setMenu (menu_esporta )
        piede .addWidget (self .bottone_copia )
        piede .addWidget (self .bottone_esporta_srt )
        piede .addWidget (self .bottone_esporta )
        c .addLayout (piede )
        return card
    def dragEnterEvent (self ,evento ):
        if evento .mimeData ().hasUrls ():
            evento .acceptProposedAction ()
    def dropEvent (self ,evento ):
        percorsi =[u .toLocalFile ()for u in evento .mimeData ().urls ()]
        self .aggiungi_file (espandi_percorsi (percorsi ))
    def scegli_file (self ):
        percorsi ,_ =QFileDialog .getOpenFileNames (
        self ,"Scegli uno o piu' file","",
        "Video e audio (*.mp4 *.mov *.mkv *.avi *.webm *.mp3 *.wav *.m4a)")
        if percorsi :
            self .aggiungi_file (percorsi )
    def aggiungi_file (self ,percorsi ):
        nuove =[]
        for p in percorsi :
            if p not in self .selezionati :
                self .selezionati .append (p )
            if not any (str (t ["video"])==str (p )for t in self .trascrizioni ):
                clip =clip_vuota (p )
                self .trascrizioni .append (clip )
                nuove .append (clip )
        self .aggiorna_selezione ()
        if nuove :
            primo =next (i for i ,t in enumerate (self .trascrizioni )if t is nuove [0 ])
            self .ricostruisci_combo (primo )
    def svuota_selezione (self ):
        togliere ={str (p )for p in self .selezionati }
        self .selezionati .clear ()
        self .aggiorna_selezione ()
        self .rimuovi_clip_vuote (togliere )
    def ricostruisci_combo (self ,indice =0 ):
        self .combo_trascrizioni .blockSignals (True )
        self .combo_trascrizioni .clear ()
        for t in self .trascrizioni :
            _QComboBox .addItem (self .combo_trascrizioni ,self .etichetta (t ))
        if self .trascrizioni :
            self .combo_trascrizioni .setCurrentIndex (max (0 ,min (indice ,len (self .trascrizioni )-1 )))
        self .combo_trascrizioni .blockSignals (False )
        if self .trascrizioni :
            self .cambia_trascrizione (self .combo_trascrizioni .currentIndex ())
        else :
            self .anteprima .scarica ()
            self .mostra ()
            self .timeline_tempo (0.0 )
    def rimuovi_clip_vuote (self ,video ):
        in_lavoro ={str (v )for v ,_ in self .coda }
        if self .lavoro is not None and self .lavoro .isRunning ():
            in_lavoro .add (str (self .lavoro .video ))
        via =[t for t in self .trascrizioni
        if e_clip_vuota (t )and str (t ["video"])in video and str (t ["video"])not in in_lavoro ]
        if not via :
            return
        i =self .combo_trascrizioni .currentIndex ()
        scelta =self .trascrizioni [i ]if 0 <=i <len (self .trascrizioni )else None
        self .trascrizioni [:]=[t for t in self .trascrizioni if not any (t is x for x in via )]
        nuovo =next ((k for k ,t in enumerate (self .trascrizioni )if t is scelta ),max (0 ,i -1 ))
        self ._storico ={k :v for k ,v in self ._storico .items ()
        if k [0 ]not in {id (x )for x in via }}
        self .ricostruisci_combo (nuovo )
        self .aggiorna_chiudi ()
    def aggiorna_chiudi (self ):
        bottone =getattr (self ,"bottone_chiudi_tl",None )
        if bottone is None :
            return
        da_chiudere =bool (self .trascrizioni or self .selezionati )
        bottone .setEnabled (da_chiudere and not self .occupato ()and not self ._esporta_attivo )
    def chiudi_tutto (self ):
        if self .occupato ()or self ._esporta_attivo :
            self .imposta_stato ("Aspetta la fine del lavoro in corso, poi potrai chiudere tutto.",
            errore =True )
            return
        if any (not e_clip_vuota (t )for t in self .trascrizioni ):
            risposta =QMessageBox .question (
            self ,"Chiudi tutto",
            "Chiudo tutte le clip e i sottotitoli? Quello che non hai salvato "
            "(SRT, progetto o video) andra' perso.")
            if risposta !=QMessageBox .StandardButton .Yes :
                return
        self .anteprima .scarica ()
        self .selezionati .clear ()
        self .trascrizioni .clear ()
        self ._storico .clear ()
        self ._cache_timeline .clear ()
        self ._durate_video .clear ()
        self ._riga_attiva =-1
        self .btn_orig .setChecked (True )
        self .log .clear ()
        self .barra .setRange (0 ,100 )
        self .barra .setValue (0 )
        self .aggiorna_selezione ()
        self .ricostruisci_combo (0 )
        self .sinistra .setCurrentIndex (0 )
        self .aggiorna_pulsante ()
        self .imposta_stato ("Tutto chiuso: scegli un'altra clip.")
    def aggiorna_selezione (self ):
        self .lista_file .clear ()
        for p in self .selezionati :
            self .lista_file .addItem (Path (p ).name )
        pieno =bool (self .selezionati )
        self .lista_file .setVisible (pieno )
        self .bottone_svuota .setEnabled (pieno )
        if pieno and not self .occupato ():
            n =len (self .selezionati )
            self .imposta_stato (f"{n } file pronto: premi Trascrivi"if n ==1
            else f"{n } file pronti: premi Trascrivi")
        self .aggiorna_pulsante ()
    def cambia_modo (self ,*argomenti ):
        if self ._modo_prec in self ._limiti :
            self ._limiti [self ._modo_prec ]=self .spin_limite .value ()
        modo =self .combo_modo .currentData ()
        if modo =="parole":
            self .spin_limite .setRange (1 ,20 )
            self .spin_limite .setSuffix (" parole")
        elif modo =="caratteri":
            self .spin_limite .setRange (10 ,120 )
            self .spin_limite .setSuffix (" caratteri")
        if modo in self ._limiti :
            self .spin_limite .setValue (self ._limiti [modo ])
        self .spin_limite .setEnabled (modo !="frase")
        self ._modo_prec =modo
    def modo_corrente (self ):
        modo =self .combo_modo .currentData ()
        return modo ,(0 if modo =="frase"else self .spin_limite .value ())
    def imposta_lunghezza (self ,modo ,limite ):
        self .combo_modo .setCurrentIndex (self .combo_modo .findData (modo ))
        if modo !="frase":
            self .spin_limite .setValue (limite )
    def rigenera (self ,t ,modo ,limite ):
        t ["modo"],t ["limite"]=modo ,limite
        regole =self .regole_glossario ()
        punt =self .punteggiatura_corrente ()
        tempi =self .regole_tempi ()
        t ["orig"]=blocchi_da_segmenti (t ["segmenti"],modo ,limite ,regole ,punt ,tempi )
        if t ["segmenti_trad"]is not None :
            t ["trad"]=blocchi_da_segmenti (t ["segmenti_trad"],modo ,limite ,regole ,punt ,tempi )
        t ["modificata"]=False
        self ._storico ={k :v for k ,v in self ._storico .items ()if k [0 ]!=id (t )}
        if self .valore_imp ("srt_automatico")and not e_clip_vuota (t ):
            try :
                salva_srt_automatico (t ["orig"],self .percorso_srt (t ,0 ))
                if t ["trad"]is not None :
                    salva_srt_automatico (t ["trad"],self .percorso_srt (t ,1 ))
            except OSError as e :
                self .imposta_stato (f"SRT non salvato: {e }",errore =True )
    def applica_lunghezza (self ):
        i =self .combo_trascrizioni .currentIndex ()
        if i <0 :
            return
        t =self .trascrizioni [i ]
        if e_clip_vuota (t ):
            self .imposta_stato ("Prima trascrivi la clip: poi potrai cambiare la lunghezza.",
            errore =True )
            return
        if t ["modificata"]:
            risposta =QMessageBox .question (
            self ,"Applica lunghezza",
            "Hai modificato dei testi a mano: ridividendo i sottotitoli le modifiche "
            "andranno perse. Continuare?")
            if risposta !=QMessageBox .StandardButton .Yes :
                return
        modo ,limite =self .modo_corrente ()
        self .rigenera (t ,modo ,limite )
        self .mostra ()
        self .imposta_stato (f"Fatto: {descrivi_lunghezza (modo ,limite )}. SRT aggiornati.")
    def aggiorna_traduzione (self ,attiva ):
        self .combo_dest .setEnabled (attiva )
    def leggi_impostazioni (self ):
        return {
        "motore":self .combo_motore .currentData (),
        "modello":self .combo_modello .currentData (),
        "gpu":self .check_gpu .isChecked (),
        "lingua":self .combo_lingua .currentData (),
        "traduci":self .check_traduci .isChecked (),
        "dest":self .combo_dest .currentData (),
        "vocabolario":self .campo_vocabolario .text (),
        "modo":self .modo_corrente ()[0 ],
        "limite":self .modo_corrente ()[1 ],
        "isola_voce":self .check_voce .isChecked (),
        "glossario":self .regole_glossario (),
        "punteggiatura":self .punteggiatura_corrente (),
        **self .impostazioni_avanzate (),
        "regole_tempi":self .regole_tempi (),
        }
    def valore_imp (self ,chiave ):
        base =IMP_AVANZATE_BASE [chiave ]
        v =self .impostazioni .value ("imp/"+chiave ,base )
        try :
            if isinstance (base ,bool ):
                return _vero (v )
            if isinstance (base ,int ):
                return int (float (v ))
            if isinstance (base ,float ):
                return float (v )
            return str (v )
        except (TypeError ,ValueError ):
            return base
    def impostazioni_avanzate (self ):
        return {k :self .valore_imp (k )for k in IMP_AVANZATE_BASE }
    def regole_tempi (self ):
        return {"durata_min":self .valore_imp ("durata_min"),"pausa_min":self .valore_imp ("pausa_min"),
        "cps_max":self .valore_imp ("cps_max")}
    def occupato (self ):
        return (self .lavoro is not None and self .lavoro .isRunning ())or bool (self .coda )
    def aggiorna_pulsante (self ):
        occupato =self .occupato ()
        self .bottone_trascrivi .setEnabled (bool (self .selezionati )and not occupato )
        self .bottone_trascrivi .setText ("Trascrizione in corso..."if occupato else "Trascrivi")
        for w in (getattr (self ,"barra_stato",None ),getattr (self ,"etichetta_barra_stato",None )):
            if w is not None :
                w .setVisible (occupato )
        self .aggiorna_chiudi ()
    def imposta_stato (self ,testo ,errore =False ):
        self .stato .setText (testo )
        self .stato .setProperty ("errore",errore )
        self .stato .style ().unpolish (self .stato )
        self .stato .style ().polish (self .stato )
        stato_tl =getattr (self ,"stato_tl",None )
        if stato_tl is not None and (self ._esporta_attivo or errore ):
            stato_tl .setText (testo )
            stato_tl .setProperty ("errore",errore )
            stato_tl .style ().unpolish (stato_tl )
            stato_tl .style ().polish (stato_tl )
            stato_tl .setVisible (bool (testo ))
    def avvia (self ):
        if hasattr (self ,"componenti")and self .componenti .occupato ():
            self .imposta_stato ("Aspetta la fine dell'installazione.",errore =True )
            return
        if not self .selezionati or self .occupato ():
            return
        imp =self .leggi_impostazioni ()
        for p in self .selezionati :
            self .coda .append ((p ,imp ))
        self .selezionati .clear ()
        self .aggiorna_selezione ()
        self .log .clear ()
        self .prossimo ()
    def prossimo (self ):
        if (self .lavoro is not None and self .lavoro .isRunning ())or not self .coda :
            self .aggiorna_pulsante ()
            return
        if self .lavoro is not None :
            self .lavoro .wait ()
        video ,imp =self .coda .pop (0 )
        self .imposta_stato (f"Trascrivo {Path (video ).name }  (in coda: {len (self .coda )})")
        self .barra .setRange (0 ,100 )
        self .barra .setValue (0 )
        self .lavoro =Trascrittore (video ,imp )
        self .lavoro .messaggio .connect (self .scrivi_log )
        self .lavoro .progresso .connect (self .imposta_progresso )
        self .lavoro .finito .connect (self .alla_fine )
        self .lavoro .errore .connect (self .su_errore )
        self .lavoro .finished .connect (self .prossimo )
        self .lavoro .start ()
        self .aggiorna_pulsante ()
    def imposta_progresso (self ,valore ):
        if valore <0 :
            self .barra .setRange (0 ,0 )
        else :
            self .barra .setRange (0 ,100 )
            self .barra .setValue (valore )
        barra_stato =getattr (self ,"barra_stato",None )
        if barra_stato is not None :
            if valore <0 :
                barra_stato .setRange (0 ,0 )
            else :
                barra_stato .setRange (0 ,100 )
                barra_stato .setValue (valore )
        barra_tl =getattr (self ,"barra_tl",None )
        if barra_tl is not None and self ._esporta_attivo :
            if valore <0 :
                barra_tl .setRange (0 ,0 )
            else :
                barra_tl .setRange (0 ,100 )
                barra_tl .setValue (valore )
    def percorso_srt (self ,t ,versione ):
        codice =(t ["codice_orig"]if versione ==0 else t ["codice_dest"])or "und"
        video =Path (t ["video"])
        suffisso =suffisso_lunghezza (t ["modo"],t ["limite"])
        return video .with_name (f"{video .stem }.{codice }{suffisso }.srt")
    def alla_fine (self ,t ):
        posto =next ((i for i ,x in enumerate (self .trascrizioni )
        if e_clip_vuota (x )and str (x ["video"])==str (t ["video"])),None )
        if posto is None :
            self .trascrizioni .append (t )
            posto =len (self .trascrizioni )-1
            nuova_voce =True
        else :
            vecchia =self .trascrizioni [posto ]
            self ._storico ={k :v for k ,v in self ._storico .items ()if k [0 ]!=id (vecchia )}
            self .trascrizioni [posto ]=t
            nuova_voce =False
        salva_srt =self .valore_imp ("srt_automatico")
        errore_srt =None
        if salva_srt :
            try :
                salva_srt_automatico (t ["orig"],self .percorso_srt (t ,0 ))
                if t ["trad"]is not None :
                    salva_srt_automatico (t ["trad"],self .percorso_srt (t ,1 ))
            except OSError as e :
                errore_srt =e
        if t ["trad"]is not None :
            self .btn_trad .setChecked (True )
        if nuova_voce :
            _QComboBox .addItem (self .combo_trascrizioni ,self .etichetta (t ))
            self .combo_trascrizioni .setCurrentIndex (posto )
        else :
            _QComboBox .setItemText (self .combo_trascrizioni ,posto ,self .etichetta (t ))
            if self .combo_trascrizioni .currentIndex ()==posto :
                self .cambia_trascrizione (posto )
            else :
                self .combo_trascrizioni .setCurrentIndex (posto )
        self .imposta_stato ("Fatto! SRT salvato accanto al video."if salva_srt
        else "Fatto! Usa Esporta SRT per salvare i sottotitoli.")
        if errore_srt :
            self .imposta_stato (f"SRT non salvato: {errore_srt }",errore =True )
    def su_errore (self ,testo ):
        testo =T (testo )
        self .log .append (f"{T ('Errore')}: {testo }")
        self .imposta_stato (f"{T ('Errore')}: {testo }",errore =True )
        self .barra .setRange (0 ,100 )
        self .barra .setValue (0 )
    def errore_esportazione (self ,testo ):
        self .su_errore (testo )
        self ._fine_esportazione ()
    def corrente (self ):
        i =self .combo_trascrizioni .currentIndex ()
        if i <0 :
            return None ,0 ,[]
        t =self .trascrizioni [i ]
        versione =1 if (self .btn_trad .isChecked ()and t ["trad"]is not None )else 0
        return t ,versione ,(t ["trad"]if versione ==1 else t ["orig"])
    def cambia_trascrizione (self ,indice ):
        if indice <0 :
            return
        t =self .trascrizioni [indice ]
        ha_trad =t ["trad"]is not None
        self .btn_trad .setEnabled (ha_trad )
        (self .btn_trad if (ha_trad and self .btn_trad .isChecked ())else self .btn_orig ).setChecked (True )
        self .mostra ()
        self .aggiorna_editor_preview (forza =True )
        if hasattr (self ,"sinistra")and not e_clip_vuota (t ):
            self .sinistra .setCurrentIndex (1 )
        self .carica_video_editor ()
    def mostra (self ):
        t ,versione ,blocchi =self .corrente ()
        attivo =t is not None
        con_sottotitoli =attivo and not e_clip_vuota (t )
        self .bottone_copia .setEnabled (con_sottotitoli )
        self .bottone_esporta .setEnabled (con_sottotitoli )
        self .bottone_esporta_srt .setEnabled (con_sottotitoli )
        self .bottone_applica .setEnabled (con_sottotitoli )
        for b in getattr (self ,"_bottoni_modifica",[]):
            b .setEnabled (con_sottotitoli )
        self .aggiorna_chiudi ()
        for widget in (self .combo_trascrizioni ,self .btn_orig ,self .btn_trad ):
            widget .setVisible (attivo )
        if not attivo :
            self .pagine .setCurrentIndex (0 )
            self ._popolando =True
            self .tabella .setRowCount (0 )
            self ._popolando =False
            self .info .setText ("")
            self .bottone_dubbi .setEnabled (False )
            self .aggiorna_timeline ()
            self .aggiorna_editor_preview (forza =True )
            return
        if not con_sottotitoli :
            self .pagine .setCurrentIndex (0 )
            self ._popolando =True
            self .tabella .setRowCount (0 )
            self ._popolando =False
            self ._riga_attiva =-1
            self .aggiorna_info ()
            self .aggiorna_timeline ()
            self .aggiorna_editor_preview (forza =True )
            return
        self .pagine .setCurrentIndex (1 )
        self ._riga_attiva =-1
        evidenzia =QBrush (QColor (245 ,158 ,11 ,70 ))
        self ._popolando =True
        self .tabella .setRowCount (len (blocchi ))
        for i ,(inizio ,fine ,testo ,dubbio )in enumerate (blocchi ):
            valori =(formatta_tempo (inizio ),formatta_tempo (fine ),testo )
            for colonna ,valore in enumerate (valori ):
                item =QTableWidgetItem (valore )
                if colonna <2 :
                    item .setFlags (item .flags ()&~Qt .ItemFlag .ItemIsEditable )
                    item .setFont (self .font_tempi )
                if dubbio :
                    item .setBackground (evidenzia )
                self .tabella .setItem (i ,colonna ,item )
        self .tabella .resizeRowsToContents ()
        self ._popolando =False
        self .aggiorna_info ()
        self .aggiorna_timeline ()
        self .aggiorna_editor_preview (forza =True )
    def aggiorna_info (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        if e_clip_vuota (t ):
            self .info .setText (T ("Clip pronta: premi Trascrivi per creare i sottotitoli"))
            self .bottone_dubbi .setEnabled (False )
            return
        testo_info =T ("Audio: {lingua}",lingua =nome_lingua (t ["codice_orig"]))
        if t ["trad"]is not None :
            testo_info +="  ·  "+T ("Traduzione: {lingua}",lingua =nome_lingua (t ["codice_dest"]))
        testo_info +="  ·  "+T ("{n} righe ({descr})",n =len (blocchi ),
        descr =descrivi_lunghezza (t ["modo"],t ["limite"]))
        dubbie =sum (1 for b in blocchi if b [3 ])
        if dubbie :
            testo_info +="  ·  "+T ("{n} da controllare (evidenziate)",n =dubbie )
        self .info .setText (testo_info )
        self .bottone_dubbi .setEnabled (dubbie >0 )
    def testo_modificato (self ,item ):
        if self ._popolando or item .column ()!=2 :
            return
        t ,_ ,blocchi =self .corrente ()
        riga =item .row ()
        if riga >=len (blocchi ):
            return
        self .salva_per_annulla ()
        blocchi [riga ][2 ]=item .text ()
        t ["modificata"]=True
        if blocchi [riga ][3 ]:
            blocchi [riga ][3 ]=False
            self ._popolando =True
            for colonna in range (3 ):
                self .tabella .item (riga ,colonna ).setBackground (QBrush ())
            self ._popolando =False
            self .aggiorna_info ()
        self .aggiorna_etichetta_blocco ()
        self .aggiorna_editor_preview (forza =True )
    def prossima_dubbia (self ):
        _ ,_ ,blocchi =self .corrente ()
        if not blocchi :
            return
        partenza =self .tabella .currentRow ()
        for passo in range (1 ,len (blocchi )+1 ):
            i =(partenza +passo )%len (blocchi )
            if blocchi [i ][3 ]:
                self .tabella .setCurrentCell (i ,2 )
                self .tabella .scrollToItem (self .tabella .item (i ,2 ))
                return
    def etichetta (self ,t ):
        nome =Path (t ["video"]).name
        if e_clip_vuota (t ):
            return f"{nome }  ({T ('da trascrivere')})"
        orig =nome_lingua (t ["codice_orig"])
        if t ["trad"]is not None :
            return f"{nome }  ({orig } -> {nome_lingua (t ['codice_dest'])})"
        return f"{nome }  ({orig })"
    def aggiungi_cartella (self ):
        cartella =QFileDialog .getExistingDirectory (self ,"Scegli una cartella")
        if not cartella :
            return
        risposta =QMessageBox .question (self ,"Cartella","Includere anche le sottocartelle?")
        trovati =espandi_percorsi ([cartella ],risposta ==QMessageBox .StandardButton .Yes )
        if not trovati :
            self .imposta_stato ("Nessun video o audio in quella cartella.",errore =True )
            return
        self .aggiungi_file (trovati )
    def salva_progetto (self ):
        da_salvare =[t for t in self .trascrizioni if not e_clip_vuota (t )]
        if not da_salvare :
            self .imposta_stato ("Non c'e' ancora niente da salvare.",errore =True )
            return
        percorso ,_ =QFileDialog .getSaveFileName (
        self ,"Salva progetto","progetto.sottotitoli",
        "Progetto sottotitoli (*.sottotitoli)")
        if percorso :
            if not self ._prova_a_salvare (percorso ,json .dumps (
            {"versione":1 ,"trascrizioni":da_salvare },ensure_ascii =False )):
                return
            for t in da_salvare :
                self ._segna_salvata (t )
            self .imposta_stato (f"Progetto salvato: {Path (percorso ).name }")
    def apri_progetto (self ):
        percorso ,_ =QFileDialog .getOpenFileName (
        self ,"Apri progetto","","Progetto sottotitoli (*.sottotitoli)")
        if percorso :
            self .carica_progetto (percorso )
    def carica_progetto (self ,percorso ):
        try :
            with open (percorso ,encoding ="utf-8")as f :
                nuove =json .load (f )["trascrizioni"]
            for t in nuove :
                for chiave in ("video","orig","codice_orig","modo","limite","segmenti"):
                    t [chiave ]
                t .setdefault ("trad",None )
                t .setdefault ("codice_dest",None )
                t .setdefault ("segmenti_trad",None )
                t .setdefault ("modificata",False )
        except Exception as e :
            self .imposta_stato (f"Progetto non valido: {e }",errore =True )
            return
        prima =len (self .trascrizioni )
        for t in nuove :
            self .trascrizioni .append (t )
            _QComboBox .addItem (self .combo_trascrizioni ,self .etichetta (t ))
        if nuove :
            self .combo_trascrizioni .setCurrentIndex (prima )
        self .imposta_stato (f"Aperte {len (nuove )} trascrizioni.")
    def costruisci_interfaccia (self ):
        for azione in self .findChildren (_QAction ):
            azione .deleteLater ()
        for menu in self .menuBar ().findChildren (QMenu ):
            menu .deleteLater ()
        self .menuBar ().clear ()
        self .crea_menu ()
        self .schede =QTabWidget ()
        self .schede .addTab (self .crea_pagina_timeline (),T ("Editor"))
        self .schede .addTab (self .crea_pagina_impostazioni (),T ("Impostazioni"))
        self .schede .currentChanged .connect (self .scheda_cambiata )
        self .setCentralWidget (self .schede )
        if not hasattr (self ,"barra_stato"):
            self .etichetta_barra_stato =QLabel ("Trascrizione in corso...")
            self .barra_stato =QProgressBar ()
            self .barra_stato .setTextVisible (False )
            self .barra_stato .setFixedSize (160 ,10 )
            self .barra_stato .setRange (0 ,100 )
            for w in (self .etichetta_barra_stato ,self .barra_stato ):
                w .setVisible (False )
                self .statusBar ().addPermanentWidget (w )
    def crea_pagina_impostazioni (self ):
        pagina =PaginaColonne ()
        pagina .setObjectName ("radice")
        layout =pagina
        card ,c =crea_card ("Lingua del programma")
        self .combo_lingua_ui =QComboBox ()
        for nome ,codice in NOMI_LINGUE_UI :
            _QComboBox .addItem (self .combo_lingua_ui ,nome ,codice )
        self .combo_lingua_ui .addItem ("Di sistema","sistema")
        self .combo_lingua_ui .setCurrentIndex (self .combo_lingua_ui .findData (self .lingua_scelta ))
        self .combo_lingua_ui .currentIndexChanged .connect (self .lingua_scelta_cambiata )
        form =QFormLayout ()
        form .addRow ("Lingua",self .combo_lingua_ui )
        c .addLayout (form )
        nota =QLabel ("Cambia subito la lingua dei menu, dei pulsanti e dei messaggi.")
        nota .setObjectName ("tenue")
        nota .setWordWrap (True )
        c .addWidget (nota )
        layout .addWidget (card )
        card ,c =crea_card ("Aspetto")
        self .combo_tema_ui =QComboBox ()
        for nome ,chiave in (("Chiaro","chiaro"),("Scuro","scuro"),("Di sistema","sistema")):
            self .combo_tema_ui .addItem (nome ,chiave )
        self .combo_tema_ui .setCurrentIndex (self .combo_tema_ui .findData (self .tema_scelto ))
        self .combo_tema_ui .currentIndexChanged .connect (
        lambda i :self .imposta_tema (self .combo_tema_ui .itemData (i )))
        form =QFormLayout ()
        form .addRow ("Tema",self .combo_tema_ui )
        c .addLayout (form )
        layout .addWidget (card )
        if not hasattr (self ,"componenti"):
            self .componenti =GestoreComponenti (self )
        self .componenti .crea (layout )
        self ._aggiungi_impostazioni_avanzate (layout )
        pagina .disponi (1 )
        area =QScrollArea ()
        area .setWidgetResizable (True )
        area .setFrameShape (QFrame .Shape .NoFrame )
        area .setHorizontalScrollBarPolicy (Qt .ScrollBarPolicy .ScrollBarAlwaysOff )
        area .setWidget (pagina )
        return area
    def _lega (self ,chiave ,widget ):
        valore =self .valore_imp (chiave )
        nome ="imp/"+chiave
        if isinstance (widget ,_QCheckBox ):
            widget .setChecked (bool (valore ))
            widget .toggled .connect (lambda v :self .impostazioni .setValue (nome ,bool (v )))
        elif isinstance (widget ,SliderValore ):
            widget .setValue (valore )
            widget .valueChanged .connect (lambda v :self .impostazioni .setValue (nome ,v ))
        elif isinstance (widget ,_QComboBox ):
            widget .setCurrentIndex (max (0 ,widget .findData (valore )))
            widget .currentIndexChanged .connect (
            lambda i :self .impostazioni .setValue (nome ,widget .itemData (i )))
        return widget
    def _aggiungi_impostazioni_avanzate (self ,layout ):
        def scheda (titolo ):
            card ,c =crea_card (titolo )
            layout .addWidget (card )
            return c
        def nota (c ,testo ):
            etichetta =QLabel (testo )
            etichetta .setObjectName ("tenue")
            etichetta .setWordWrap (True )
            c .addWidget (etichetta )
        def gruppo (c ,testo ):
            etichetta =QLabel (testo )
            etichetta .setObjectName ("tenue")
            etichetta .setStyleSheet ("font-weight: 600; padding-top: 6px;")
            c .addWidget (etichetta )
        def modulo (c ):
            f =QFormLayout ()
            f .setSpacing (8 )
            f .setRowWrapPolicy (QFormLayout .RowWrapPolicy .WrapLongRows )
            f .setLabelAlignment (Qt .AlignmentFlag .AlignLeft |Qt .AlignmentFlag .AlignVCenter )
            c .addLayout (f )
            return f
        def combo (*voci ):
            cb =QComboBox ()
            for nome ,dato in voci :
                cb .addItem (nome ,dato )
            return cb
        c =scheda ("Precisione dei tempi")
        c .addWidget (self ._lega ("rifinisci_inizio",
        QCheckBox ("Rifinisci l'inizio con il rilevamento della voce")))
        nota (c ,"Se Whisper fa partire un sottotitolo mentre ancora non si parla, l'inizio viene "
        "portato sull'attacco reale della voce.")
        c .addWidget (self ._lega ("rifinisci_fine",
        QCheckBox ("Rifinisci anche la fine con il rilevamento della voce")))
        nota (c ,"Se un sottotitolo resta acceso nel silenzio dopo che si e' smesso di parlare, la "
        "fine viene riportata dove la voce si ferma. Funziona meglio con 'Isola la voce'.")
        f =modulo (c )
        f .addRow ("Soglia di silenzio",self ._lega ("soglia_silenzio_db",
        SliderValore (-60 ,-20 ,suffisso ="dB")))
        f .addRow ("Margine prima della voce",self ._lega ("margine_voce_ms",
        SliderValore (0 ,300 ,passo =10 ,suffisso ="ms")))
        f .addRow ("Margine dopo la voce",self ._lega ("margine_fine_ms",
        SliderValore (0 ,300 ,passo =10 ,suffisso ="ms")))
        f .addRow ("Anticipo / ritardo globale",self ._lega ("anticipo_ms",
        SliderValore (-2000 ,2000 ,passo =10 ,suffisso ="ms",zero ="Nessuno")))
        gruppo (c ,"Rilevamento del parlato (VAD)")
        c .addWidget (self ._lega ("vad",QCheckBox ("Salta i silenzi durante la trascrizione")))
        f =modulo (c )
        f .addRow ("Pausa minima",self ._lega ("vad_silenzio_ms",
        SliderValore (100 ,2000 ,passo =50 ,suffisso ="ms")))
        f .addRow ("Soglia del parlato",self ._lega ("vad_soglia",
        SliderValore (0.1 ,0.9 ,passo =0.05 ,decimali =2 )))
        f .addRow ("Margine attorno al parlato",self ._lega ("vad_margine_ms",
        SliderValore (0 ,1000 ,passo =50 ,suffisso ="ms")))
        nota (c ,"Il rilevamento del parlato vale solo con faster-whisper. "
        "Le modifiche valgono dalla prossima trascrizione.")
        c =scheda ("Regole di lettura")
        f =modulo (c )
        f .addRow ("Durata minima",self ._lega ("durata_min",
        SliderValore (0 ,3 ,passo =0.05 ,decimali =2 ,suffisso ="s",zero ="Disattivata")))
        f .addRow ("Pausa minima tra sottotitoli",self ._lega ("pausa_min",
        SliderValore (0 ,0.5 ,passo =0.01 ,decimali =2 ,suffisso ="s",zero ="Disattivata")))
        f .addRow ("Velocita' massima di lettura",self ._lega ("cps_max",
        SliderValore (0 ,40 ,suffisso ="car/s",zero ="Disattivata")))
        nota (c ,"La durata minima allunga i sottotitoli troppo brevi solo se c'e' spazio. "
        "Le righe piu' veloci del limite vengono segnalate come da controllare. "
        "Valgono per le nuove trascrizioni e quando ridividi i sottotitoli.")
        c =scheda ("Qualita' di trascrizione")
        f =modulo (c )
        f .addRow ("Precisione",self ._lega ("qualita",combo (
        ("Veloce","veloce"),("Equilibrata","equilibrato"),("Precisa (piu' lenta)","preciso"))))
        c .addWidget (self ._lega ("condizione_precedente",
        QCheckBox ("Ricorda il testo precedente (discorsi lunghi e continui)")))
        nota (c ,"Con 'Ricorda il testo precedente' il testo ha piu' contesto, ma Whisper puo' "
        "ripetere frasi o propagare un errore.")
        c =scheda ("Esportazione")
        f =modulo (c )
        f .addRow ("Codifica video",self ._lega ("encoder",combo (
        ("CPU (libx264)","cpu"),("GPU NVIDIA (NVENC, piu' veloce)","nvenc"))))
        f .addRow ("Qualita' video (CRF)",self ._lega ("crf",SliderValore (14 ,28 )))
        f .addRow ("Velocita' di codifica",self ._lega ("preset_video",combo (
        ("Molto veloce","veryfast"),("Veloce","fast"),("Equilibrata","medium"),
        ("Lenta (file piu' piccolo)","slow"))))
        nota (c ,"CRF piu' basso = qualita' migliore e file piu' grande (18 e' quasi senza perdite). "
        "La velocita' vale solo per la codifica su CPU; se la GPU non e' disponibile si usa la CPU.")
        c .addWidget (self ._lega ("srt_automatico",
        QCheckBox ("Salva l'SRT accanto al video dopo la trascrizione")))
        f =modulo (c )
        cb_cartella =self ._lega ("cartella_modo",combo (
        ("Ricorda l'ultima usata","ultima"),("Accanto al video","video"),
        ("Cartella fissa","fissa")))
        f .addRow ("Cartella proposta",cb_cartella )
        riga =QHBoxLayout ()
        campo_cartella =QLineEdit (self .valore_imp ("cartella_fissa"))
        campo_cartella .setReadOnly (True )
        scegli =QPushButton ("Scegli...")
        riga .addWidget (campo_cartella ,1 )
        riga .addWidget (scegli )
        f .addRow ("Cartella fissa",riga )
        def aggiorna_cartella ():
            fissa =cb_cartella .currentData ()=="fissa"
            campo_cartella .setEnabled (fissa )
            scegli .setEnabled (fissa )
        def scegli_cartella ():
            cartella =QFileDialog .getExistingDirectory (
            self ,"Scegli una cartella",campo_cartella .text ()or "")
            if cartella :
                campo_cartella .setText (cartella )
                self .impostazioni .setValue ("imp/cartella_fissa",cartella )
        scegli .clicked .connect (lambda _ =False :scegli_cartella ())
        cb_cartella .currentIndexChanged .connect (lambda _ =0 :aggiorna_cartella ())
        aggiorna_cartella ()
        c =scheda ("Timeline")
        ck =self ._lega ("tl_segui",QCheckBox ("Il cursore segue il video durante la riproduzione"))
        ck .toggled .connect (lambda v :setattr (self ,"tl_segui",bool (v )))
        self .tl_segui =self .valore_imp ("tl_segui")
        c .addWidget (ck )
        f =modulo (c )
        cb_zoom =self ._lega ("tl_zoom",combo (
        ("Tutto il video",0 ),("30 secondi",30 ),("1 minuto",60 ),("3 minuti",180 ),
        ("10 minuti",600 )))
        def zoom_cambiato (_ =0 ):
            self .timeline .zoom_iniziale =int (cb_zoom .currentData ()or 0 )
        cb_zoom .currentIndexChanged .connect (zoom_cambiato )
        zoom_cambiato ()
        f .addRow ("Zoom all'apertura",cb_zoom )
        nota (c ,"Il tasto 'Adatta' mostra sempre tutto il video.")
    def lingua_scelta_cambiata (self ,indice ):
        scelta =self .combo_lingua_ui .itemData (indice )
        QTimer .singleShot (0 ,lambda :self .cambia_lingua (scelta ))
    def cambia_lingua (self ,scelta ):
        if scelta ==self .lingua_scelta :
            return
        self .lingua_scelta =scelta
        self .impostazioni .setValue ("lingua_ui",scelta )
        stato =self .salva_stato_ui ()
        imposta_lingua (risolvi_lingua (scelta ))
        self .setWindowTitle (NOME_APP )
        self .costruisci_interfaccia ()
        self .ripristina_stato_ui (stato )
        self .imposta_stato ("Lingua cambiata.")
    def salva_stato_ui (self ):
        return {
        "imp":self .leggi_impostazioni (),
        "limiti":dict (self ._limiti ),
        "log":self .log .toPlainText (),
        "stato":(self .stato .text (),bool (self .stato .property ("errore"))),
        "barra":(self .barra .minimum (),self .barra .maximum (),self .barra .value ()),
        "scheda":self .schede .currentIndex (),
        "sinistra":self .sinistra .currentIndex (),
        "sezioni":[s .bottone .isChecked ()for s in self .schede .findChildren (Sezione )],
        "trascrizione":self .combo_trascrizioni .currentIndex (),
        "versione_trad":self .btn_trad .isChecked (),
        }
    def ripristina_stato_ui (self ,st ):
        imp =st ["imp"]
        def scegli (combo ,valore ):
            i =0 if valore is None else combo .findData (valore )
            if i >=0 :
                combo .setCurrentIndex (i )
        scegli (self .combo_motore ,imp ["motore"])
        scegli (self .combo_modello ,imp ["modello"])
        scegli (self .combo_lingua ,imp ["lingua"])
        scegli (self .combo_dest ,imp ["dest"])
        self .check_gpu .setChecked (imp ["gpu"])
        self .check_traduci .setChecked (imp ["traduci"])
        self .check_voce .setChecked (imp ["isola_voce"])
        self .campo_vocabolario .setText (imp ["vocabolario"])
        self ._limiti .update (st ["limiti"])
        self .imposta_lunghezza (imp ["modo"],imp ["limite"])
        for sezione ,aperta in zip (self .schede .findChildren (Sezione ),st ["sezioni"]):
            sezione .bottone .setChecked (aperta )
        self .combo_trascrizioni .blockSignals (True )
        for t in self .trascrizioni :
            _QComboBox .addItem (self .combo_trascrizioni ,self .etichetta (t ))
        self .combo_trascrizioni .setCurrentIndex (st ["trascrizione"])
        self .combo_trascrizioni .blockSignals (False )
        i =self .combo_trascrizioni .currentIndex ()
        if i >=0 :
            t =self .trascrizioni [i ]
            self .btn_trad .setEnabled (t ["trad"]is not None )
            usa_trad =st ["versione_trad"]and t ["trad"]is not None
            (self .btn_trad if usa_trad else self .btn_orig ).setChecked (True )
        self .aggiorna_selezione ()
        self .aggiorna_pulsante ()
        self .mostra ()
        self .log .setPlainText (st ["log"])
        testo ,errore =st ["stato"]
        self .imposta_stato (testo ,errore )
        minimo ,massimo ,valore =st ["barra"]
        self .barra .setRange (minimo ,massimo )
        self .barra .setValue (valore )
        self .schede .setCurrentIndex (st ["scheda"])
        self .sinistra .setCurrentIndex (st .get ("sinistra",0 ))
        self .azioni_tema [self .tema_scelto ].setChecked (True )
    def scrivi_log (self ,testo ):
        if testo .startswith ("\u200b"):
            self .log .append (testo [1 :])
        else :
            self .log .append (T (testo ))
    def crea_pagina_timeline (self ):
        pagina =QWidget ()
        pagina .setObjectName ("radice")
        layout =QVBoxLayout (pagina )
        layout .setContentsMargins (12 ,12 ,12 ,12 )
        layout .setSpacing (0 )
        self .sinistra =QTabWidget ()
        self .sinistra .setDocumentMode (True )
        self .sinistra .addTab (self .crea_pannello_sinistro (),T ("File"))
        self .sinistra .addTab (self .crea_pannello_destro (),T ("Sottotitoli"))
        self .editor_canvas =self .anteprima .overlay
        self .editor_canvas .posizione_cambiata .connect (self .editor_posizione_cambiata )
        self .anteprima .sottotitolo .hide ()
        self .pannello_stile =PannelloStile (self .stile_ass_salvato ())
        self .pannello_stile .stile_cambiato .connect (self .stile_modificato )
        self .split_alto =QSplitter (Qt .Orientation .Horizontal )
        self .split_alto .addWidget (self .sinistra )
        self .split_alto .addWidget (self .anteprima )
        self .split_alto .addWidget (self .pannello_stile )
        self .split_alto .setCollapsible (1 ,False )
        self .pannello_stile .setMinimumWidth (410 )
        self .split_alto .setStretchFactor (0 ,3 )
        self .split_alto .setStretchFactor (1 ,4 )
        self .split_alto .setStretchFactor (2 ,0 )
        self .split_alto .setSizes ([330 ,340 ,410 ])
        card ,c =crea_card ()
        barra =QHBoxLayout ()
        self .bottone_play_tl =QPushButton ("Play")
        self .bottone_play_tl .setFixedWidth (76 )
        self .bottone_play_tl .clicked .connect (lambda _ =False :self .anteprima .play_pausa ())
        self .etichetta_tempo_tl =QLabel ("0:00.00 / 0:00.00")
        self .etichetta_tempo_tl .setObjectName ("tempoTl")
        meno =QPushButton ("\u2212")
        meno .setFixedWidth (40 )
        meno .clicked .connect (lambda _ =False :self .timeline .zoom (1 /1.5 ))
        piu =QPushButton ("+")
        piu .setFixedWidth (40 )
        piu .clicked .connect (lambda _ =False :self .timeline .zoom (1.5 ))
        adatta =QPushButton ("Adatta")
        adatta .clicked .connect (lambda _ =False :self .timeline .adatta ())
        self .bottone_stile =QPushButton ("Stile")
        self .bottone_stile .setCheckable (True )
        self .bottone_stile .setChecked (True )
        self .bottone_stile .setToolTip (T ("Mostra o nascondi il pannello Stile"))
        self .bottone_stile .toggled .connect (self .pannello_stile .setVisible )
        barra .addWidget (self .bottone_play_tl )
        barra .addWidget (self .etichetta_tempo_tl )
        barra .addStretch (1 )
        barra .addSpacing (12 )
        barra .addWidget (meno )
        barra .addWidget (piu )
        barra .addWidget (adatta )
        barra .addSpacing (12 )
        barra .addWidget (self .bottone_stile )
        self .bottone_chiudi_tl =QPushButton ("Chiudi tutto")
        self .bottone_chiudi_tl .setToolTip (
        T ("Chiude clip, sottotitoli e timeline per ripartire con un'altra clip"))
        self .bottone_chiudi_tl .setEnabled (False )
        self .bottone_chiudi_tl .clicked .connect (lambda _ =False :self .chiudi_tutto ())
        barra .addWidget (self .bottone_chiudi_tl )
        self .bottone_esporta_tl =QPushButton ("Esporta MP4")
        self .bottone_esporta_tl .setObjectName ("primario")
        self .bottone_esporta_tl .setToolTip (T ("Salva il video con i sottotitoli (scegli dove)"))
        self .bottone_esporta_tl .setEnabled (False )
        self .bottone_esporta_tl .clicked .connect (lambda _ =False :self .esporta_video ())
        barra .addWidget (self .bottone_esporta_tl )
        c .addLayout (barra )
        self .timeline =VistaTimeline ()
        self .timeline .zoom_iniziale =self .valore_imp ("tl_zoom")
        self .timeline .modifica_iniziata .connect (self .salva_per_annulla )
        self .timeline .posizione_richiesta .connect (self .timeline_cerca )
        self .timeline .selezionato .connect (self .timeline_selezione )
        self .timeline .modificato .connect (self .timeline_modificata )
        self .timeline .tempo_cambiato .connect (self .timeline_tempo )
        self .timeline .vista_cambiata .connect (self .sincronizza_scorrimento )
        self .timeline .menu_richiesto .connect (self .menu_timeline )
        c .addWidget (self .timeline ,1 )
        self .etichetta_blocco_tl =_QLabel ("")
        self .etichetta_blocco_tl .setWordWrap (True )
        self .etichetta_blocco_tl .setMinimumHeight (20 )
        self .etichetta_blocco_tl .setStyleSheet ("font-size: 13px;")
        c .addWidget (self .etichetta_blocco_tl )
        self .barra_scorrimento =QScrollBar (Qt .Orientation .Horizontal )
        self .barra_scorrimento .valueChanged .connect (self .timeline_scorri )
        c .addWidget (self .barra_scorrimento )
        suggerimento =QLabel ("Tasto destro su un sottotitolo: menu di modifica  \u00b7  Spazio: play/pausa  \u00b7  Canc: elimina  \u00b7  "
        "Ctrl+C / X / V: copia, taglia, incolla  \u00b7  Ctrl+K / J: dividi, unisci  \u00b7  Ctrl+Z / Y: annulla, ripeti")
        suggerimento .setObjectName ("tenue")
        suggerimento .setWordWrap (False )
        suggerimento .setSizePolicy (QSizePolicy .Policy .Ignored ,QSizePolicy .Policy .Fixed )
        c .addWidget (suggerimento )
        self .barra_tl =QProgressBar ()
        self .barra_tl .setTextVisible (False )
        self .barra_tl .setFixedHeight (8 )
        self .barra_tl .setRange (0 ,100 )
        self .barra_tl .setVisible (False )
        c .addWidget (self .barra_tl )
        self .stato_tl =QLabel ("")
        self .stato_tl .setObjectName ("stato")
        self .stato_tl .setWordWrap (True )
        self .stato_tl .setVisible (False )
        c .addWidget (self .stato_tl )
        self .split_verticale =QSplitter (Qt .Orientation .Vertical )
        self .split_verticale .addWidget (self .split_alto )
        self .split_verticale .addWidget (card )
        self .split_verticale .setChildrenCollapsible (False )
        self .split_verticale .setStretchFactor (0 ,5 )
        self .split_verticale .setStretchFactor (1 ,2 )
        self .split_verticale .setSizes ([620 ,240 ])
        layout .addWidget (self .split_verticale ,1 )
        self ._crea_scorciatoie_timeline (card )
        if not getattr (self ,"_scorciatoie_anteprima",False ):
            self ._crea_scorciatoie_timeline (self .anteprima )
            self ._scorciatoie_anteprima =True
        return pagina
    def stile_modificato (self ,stile ):
        self .impostazioni .setValue ("stile_ass",json .dumps (stile ))
        self .aggiorna_editor_preview (forza =True )
    def editor_posizione_cambiata (self ,x ,y ):
        self .pannello_stile .imposta_posizione (x ,y )
    def _stato_breve (self ,testo ):
        self .statusBar ().showMessage (T (testo ),3000 )
    def salva_per_annulla (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        storia =self ._storico .setdefault ((id (t ),versione ),{"annulla":[],"ripeti":[]})
        foto =[list (b )for b in blocchi ]
        if storia ["annulla"]and storia ["annulla"][-1 ]==foto :
            return
        storia ["annulla"].append (foto )
        del storia ["annulla"][:-100 ]
        storia ["ripeti"].clear ()
    def _torna_a (self ,t ,blocchi ,foto ,indice ):
        blocchi [:]=[list (b )for b in foto ]
        t ["modificata"]=True
        self ._dopo_modifica (indice )
    def _dopo_modifica (self ,indice ):
        _ ,_ ,blocchi =self .corrente ()
        self .mostra ()
        if blocchi :
            nuovo =max (0 ,min (indice ,len (blocchi )-1 ))
            self .timeline .imposta_selezione (nuovo ,scorri =False )
            self ._riga_attiva =nuovo
            self ._sync =True
            try :
                self .tabella .setCurrentCell (nuovo ,2 )
                self .tabella .scrollToItem (self .tabella .item (nuovo ,2 ))
            finally :
                self ._sync =False
        self .aggiorna_etichetta_blocco ()
        self .aggiorna_editor_preview (forza =True )
    def _passo_storia (self ,da ,a ,messaggio_vuoto ,messaggio ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        storia =self ._storico .get ((id (t ),versione ))
        attuale =[list (b )for b in blocchi ]
        while storia and storia [da ]:
            foto =storia [da ].pop ()
            if foto !=attuale :
                storia [a ].append (attuale )
                self ._torna_a (t ,blocchi ,foto ,self .timeline .selezione )
                self ._stato_breve (messaggio )
                return
        self ._stato_breve (messaggio_vuoto )
    def tl_annulla (self ):
        self ._passo_storia ("annulla","ripeti","Niente da annullare","Annullato")
    def tl_ripeti (self ):
        self ._passo_storia ("ripeti","annulla","Niente da ripetere","Ripetuto")
    def tl_play_pausa (self ):
        self .anteprima .play_pausa ()
    def _blocco_scelto (self ):
        t ,_ ,blocchi =self .corrente ()
        i =self .timeline .selezione
        if t is None or not (0 <=i <len (blocchi )):
            self ._stato_breve ("Seleziona prima un sottotitolo")
            return None ,None ,-1
        return t ,blocchi ,i
    def tl_elimina (self ,messaggio ="Sottotitolo eliminato (Ctrl+Z per annullare)"):
        t ,blocchi ,i =self ._blocco_scelto ()
        if i <0 :
            return
        self .salva_per_annulla ()
        del blocchi [i ]
        t ["modificata"]=True
        self ._dopo_modifica (i )
        self ._stato_breve (messaggio )
    def _riga_per_modifica (self ):
        _ ,_ ,blocchi =self .corrente ()
        i =self .timeline .selezione
        if not (0 <=i <len (blocchi )):
            i =self .tabella .currentRow ()
        return i if 0 <=i <len (blocchi )else -1
    def modifica_blocco (self ,azione ,riga ):
        t ,_ ,blocchi =self .corrente ()
        if t is None or not (0 <=riga <len (blocchi )):
            self ._stato_breve ("Seleziona prima un sottotitolo")
            return
        if azione =="unisci"and riga +1 >=len (blocchi ):
            self ._stato_breve ("Non c'e' una riga successiva da unire")
            return
        if azione =="dividi"and len (blocchi [riga ][2 ].split ())<2 :
            self ._stato_breve ("Servono almeno due parole per dividere la riga")
            return
        messaggi ={"unisci":"Righe unite (Ctrl+Z per annullare)",
        "dividi":"Riga divisa (Ctrl+Z per annullare)",
        "elimina":"Riga eliminata (Ctrl+Z per annullare)"}
        if azione not in messaggi :
            return
        self .salva_per_annulla ()
        if azione =="unisci":
            unisci_blocchi (blocchi ,riga )
        elif azione =="dividi":
            dividi_blocco (blocchi ,riga )
        else :
            del blocchi [riga ]
        t ["modificata"]=True
        self ._dopo_modifica (riga )
        self ._stato_breve (messaggi [azione ])
    def tl_dividi (self ):
        self .modifica_blocco ("dividi",self ._riga_per_modifica ())
    def tl_unisci (self ):
        self .modifica_blocco ("unisci",self ._riga_per_modifica ())
    def tl_elimina_scelto (self ):
        self .modifica_blocco ("elimina",self ._riga_per_modifica ())
    def menu_modifica (self ,riga ,posizione ):
        t ,_ ,blocchi =self .corrente ()
        if t is None or not (0 <=riga <len (blocchi )):
            return
        self .timeline .imposta_selezione (riga ,scorri =False )
        self .aggiorna_etichetta_blocco ()
        menu =QMenu (self )
        a_vai =menu .addAction (T ("Vai a questo punto del video"))
        menu .addSeparator ()
        a_dividi =menu .addAction (T ("Dividi la riga a meta'"))
        a_unisci =menu .addAction (T ("Unisci con la riga successiva"))
        menu .addSeparator ()
        a_copia =menu .addAction (T ("Copia"))
        a_incolla =menu .addAction (T ("Incolla al cursore"))
        menu .addSeparator ()
        a_elimina =menu .addAction (T ("Elimina la riga"))
        a_dividi .setEnabled (len (blocchi [riga ][2 ].split ())>1 )
        a_unisci .setEnabled (riga +1 <len (blocchi ))
        a_incolla .setEnabled (bool (self ._appunti_tl ))
        scelta =menu .exec (posizione )
        if scelta is None :
            return
        if scelta ==a_vai :
            self .timeline_selezione (riga )
        elif scelta ==a_copia :
            self .tl_copia ()
        elif scelta ==a_incolla :
            self .tl_incolla ()
        elif scelta ==a_dividi :
            self .modifica_blocco ("dividi",riga )
        elif scelta ==a_unisci :
            self .modifica_blocco ("unisci",riga )
        elif scelta ==a_elimina :
            self .modifica_blocco ("elimina",riga )
    def menu_timeline (self ,indice ,posizione ):
        self .menu_modifica (indice ,posizione )
    def tl_copia (self ):
        t ,blocchi ,i =self ._blocco_scelto ()
        if i <0 :
            return False
        self ._appunti_tl =list (blocchi [i ])
        QApplication .clipboard ().setText (blocchi [i ][2 ])
        self ._stato_breve ("Sottotitolo copiato")
        return True
    def tl_taglia (self ):
        if self .tl_copia ():
            self .tl_elimina ("Sottotitolo tagliato")
    def tl_incolla (self ):
        copiato =self ._appunti_tl
        t ,_ ,blocchi =self .corrente ()
        if t is None :
            return
        if not copiato :
            self ._stato_breve ("Niente da incollare: copia prima un sottotitolo")
            return
        durata =max (self .timeline .DURATA_MIN ,copiato [1 ]-copiato [0 ])
        inizio =max (0.0 ,self .timeline .tempo )
        for b in blocchi :
            if b [0 ]<=inizio <b [1 ]:
                inizio =b [1 ]
        limite =self .timeline .durata if self .timeline .durata >0 else float ("inf")
        successivo =min ([b [0 ]for b in blocchi if b [0 ]>=inizio ]+[limite ])
        spazio =successivo -inizio
        if spazio <self .timeline .DURATA_MIN :
            self ._stato_breve ("Non c'e' spazio qui: sposta il cursore in un punto libero")
            return
        self .salva_per_annulla ()
        fine =inizio +min (durata ,spazio )
        indice =sum (1 for b in blocchi if b [0 ]<=inizio )
        blocchi .insert (indice ,[inizio ,fine ,copiato [2 ],False ])
        t ["modificata"]=True
        self ._dopo_modifica (indice )
        self ._stato_breve ("Sottotitolo incollato")
    def _crea_scorciatoie_timeline (self ,pagina ):
        for sequenza ,funzione ,ripetibile in (
        ("Space",self .tl_play_pausa ,False ),
        ("Delete",self .tl_elimina ,False ),("Backspace",self .tl_elimina ,False ),
        ("Ctrl+C",self .tl_copia ,False ),("Ctrl+X",self .tl_taglia ,False ),
        ("Ctrl+V",self .tl_incolla ,False ),
        ("Ctrl+K",self .tl_dividi ,False ),("Ctrl+J",self .tl_unisci ,False ),
        ("Ctrl+Z",self .tl_annulla ,True ),
        ("Ctrl+Y",self .tl_ripeti ,True ),("Ctrl+Shift+Z",self .tl_ripeti ,True )):
            sc =QShortcut (QKeySequence (sequenza ),pagina )
            sc .setContext (Qt .ShortcutContext .WidgetWithChildrenShortcut )
            sc .setAutoRepeat (ripetibile )
            sc .activated .connect (lambda f =funzione :f ())
    def aggiorna_editor_preview (self ,forza =False ):
        if not hasattr (self ,"editor_canvas"):
            return
        if hasattr (self ,"schede")and self .schede .currentIndex ()!=0 :
            return
        ora =time .monotonic ()
        if not forza and ora -getattr (self ,"_ultimo_update_canvas",0.0 )<0.03 :
            return
        self ._ultimo_update_canvas =ora
        stile =self .stile_ass_salvato ()
        t ,versione ,blocchi =self .corrente ()
        tempo =self .timeline .tempo if hasattr (self ,"timeline")else 0.0
        in_riproduzione =bool (self .anteprima .in_riproduzione_ora ())
        testo ,inizio ,tempi ="",tempo ,None
        if t is not None :
            indice =blocco_attivo (blocchi ,tempo )
            if indice <0 and not in_riproduzione :
                selezione =self .timeline .selezione
                if 0 <=selezione <len (blocchi ):
                    indice =selezione
            if indice >=0 :
                testo ,inizio =blocchi [indice ][2 ],blocchi [indice ][0 ]
                tempi =tempi_blocco (t ["segmenti"]if versione ==0 else None ,blocchi [indice ])
            elif not in_riproduzione :
                testo =T ("Anteprima del sottotitolo")
        self .editor_canvas .imposta (testo ,stile ,tempo ,inizio ,tempi )
    def aggiorna_timeline (self ):
        t ,_ ,blocchi =self .corrente ()
        if hasattr (self ,"bottone_esporta_tl"):
            self .bottone_esporta_tl .setEnabled (
            t is not None and not e_clip_vuota (t )and not self ._esporta_attivo )
        if t is None :
            self .timeline .imposta_dati (None ,[],0.0 )
            self .timeline .imposta_attivita_voce ([])
            return
        video =str (t ["video"])
        info =self ._cache_timeline .get (video ,{})
        durata =self ._durate_video .get (video )or info .get ("durata")or max ([b [1 ]for b in blocchi ]+[0.0 ])
        self .timeline .imposta_dati (video ,blocchi ,durata )
        segmenti =t .get ("segmenti")or []
        intervalli =[(s .get ("inizio",0.0 ),s .get ("fine",0.0 ))
        for s in segmenti if isinstance (s ,dict )]
        if not intervalli :
            intervalli =[(b [0 ],b [1 ])for b in blocchi ]
        self .timeline .imposta_attivita_voce (intervalli )
        self .timeline .imposta_onda (info .get ("livelli",[]),info .get ("messaggio",""))
        self .timeline_tempo (self .timeline .tempo )
    def durata_video_cambiata (self ,secondi ):
        if secondi <=0 :
            return
        t ,_ ,blocchi =self .corrente ()
        if t is None or str (t ["video"])!=str (self .anteprima ._percorso ):
            return
        video =str (t ["video"])
        self ._durate_video [video ]=secondi
        if hasattr (self ,"schede")and self .schede .currentIndex ()==0 :
            self .timeline .imposta_dati (video ,blocchi ,secondi )
            self .timeline_tempo (self .timeline .tempo )
            QTimer .singleShot (500 ,lambda percorso =video :self .carica_audio_timeline (percorso ))
    def _editor_visibile (self ):
        return hasattr (self ,"schede")and self .schede .currentIndex ()==0
    def scheda_cambiata (self ,indice ):
        if indice ==0 :
            self .carica_video_editor ()
            self .timeline .setFocus ()
        else :
            self .anteprima .ferma ()
    def carica_video_editor (self ):
        if not self ._editor_visibile ():
            return
        t ,_ ,blocchi =self .corrente ()
        if t is not None :
            riga =getattr (self ,"_riga_attiva",-1 )
            if not (0 <=riga <len (blocchi )):
                riga =blocco_attivo (blocchi ,self .timeline .tempo )
            if riga <0 and blocchi :
                riga =0
            if 0 <=riga <len (blocchi ):
                self ._riga_attiva =riga
                self .timeline .imposta_selezione (riga ,scorri =False )
                posizione =blocchi [riga ][0 ]
            else :
                posizione =0.0
            self .anteprima .carica (t ["video"],posizione =posizione )
        self .aggiorna_timeline ()
        if self .anteprima .player is not None and not self .anteprima ._caricamento_in_corso :
            self .timeline .imposta_tempo (self .anteprima .player .position ()/1000.0 ,segui =False )
        if t is not None :
            QTimer .singleShot (700 ,lambda percorso =str (t ["video"]):self .carica_audio_timeline (percorso ))
        self .aggiorna_editor_preview (forza =True )
    def carica_audio_timeline (self ,video ):
        video =str (video )
        if video in self ._timeline_in_corso or not Path (video ).exists ():
            return
        info =self ._cache_timeline .setdefault (video ,{})
        if info .get ("audio_pronto"):
            return
        self ._timeline_in_corso .add (video )
        def lavoro (messaggio ,progresso ):
            risultato ={"video":video ,"picchi":[]}
            try :
                risultato ["picchi"]=calcola_picchi (video )
            except Exception :
                pass
            return risultato
        self .avvia_lavoro (lavoro ,self .audio_timeline_pronta )
    def audio_timeline_pronta (self ,risultato ):
        video =risultato ["video"]
        self ._timeline_in_corso .discard (video )
        picchi =risultato .get ("picchi")or []
        messaggio =""if picchi else "Nessuna traccia audio"
        info =self ._cache_timeline .setdefault (video ,{})
        info .update ({"livelli":costruisci_livelli (picchi ),"messaggio":messaggio ,
        "audio_pronto":True })
        if getattr (self .timeline ,"chiave",None )==video :
            self .timeline .imposta_onda (info ["livelli"],messaggio )
    def timeline_cerca (self ,secondi ):
        self .anteprima .vai_a (secondi )
    def timeline_selezione (self ,indice ):
        if indice <0 :
            return
        _ ,_ ,blocchi =self .corrente ()
        if indice >=len (blocchi ):
            return
        self ._sync =True
        try :
            self .tabella .setCurrentCell (indice ,2 )
            self .tabella .scrollToItem (self .tabella .item (indice ,2 ))
        finally :
            self ._sync =False
        self ._riga_attiva =indice
        self .anteprima .imposta_testo (blocchi [indice ][2 ])
        self .timeline_cerca (blocchi [indice ][0 ])
        self .aggiorna_etichetta_blocco ()
        self .aggiorna_editor_preview (forza =True )
    def timeline_modificata (self ):
        t ,_ ,_ =self .corrente ()
        if t is None :
            return
        t ["modificata"]=True
        scelta =self .timeline .selezione
        _ ,_ ,blocchi =self .corrente ()
        if 0 <=scelta <len (blocchi )and self .tabella .rowCount ()==len (blocchi ):
            self ._popolando =True
            try :
                inizio ,fine =blocchi [scelta ][0 ],blocchi [scelta ][1 ]
                for colonna ,valore in ((0 ,inizio ),(1 ,fine )):
                    item =self .tabella .item (scelta ,colonna )
                    if item is not None :
                        item .setText (formatta_tempo (valore ))
            finally :
                self ._popolando =False
        else :
            self .mostra ()
        if scelta >=0 :
            self .timeline_selezione (scelta )
        self .aggiorna_etichetta_blocco ()
        self .aggiorna_editor_preview (forza =True )
    def timeline_tempo (self ,secondi ):
        self .etichetta_tempo_tl .setText (
        f"{formatta_tc (secondi ,2 )} / {formatta_tc (self .timeline .durata ,2 )}")
        self .aggiorna_etichetta_blocco (secondi )
        self .aggiorna_editor_preview ()
    def aggiorna_etichetta_blocco (self ,secondi =None ):
        if not hasattr (self ,"etichetta_blocco_tl"):
            return
        tl =self .timeline
        blocchi =tl .blocchi
        indice =tl .selezione if 0 <=tl .selezione <len (blocchi )else blocco_attivo (blocchi ,tl .tempo if secondi is None else secondi )
        if indice <0 :
            testo =""
        else :
            inizio ,fine ,scritta ,_ =blocchi [indice ]
            testo =(f"#{indice +1 }   {formatta_tc (inizio ,2 )} → {formatta_tc (fine ,2 )}"
            f"   ({fine -inizio :.2f} s)\n{scritta }")
        self .etichetta_blocco_tl .setText (testo )
    def timeline_scorri (self ,valore ):
        if not self ._sync_scroll :
            self .timeline .scorri_a (valore /1000 )
    def sincronizza_scorrimento (self ):
        tl =self .timeline
        visibile =tl .larghezza_visibile ()
        self ._sync_scroll =True
        self .barra_scorrimento .setRange (0 ,int (max (0.0 ,tl .durata -visibile )*1000 ))
        self .barra_scorrimento .setPageStep (int (visibile *1000 ))
        self .barra_scorrimento .setValue (int (tl .offset *1000 ))
        self ._sync_scroll =False
    def su_riproduzione (self ,in_riproduzione ):
        if hasattr (self ,"bottone_play_tl"):
            self .bottone_play_tl .setText ("Pausa"if in_riproduzione else "Play")
    def punteggiatura_corrente (self ):
        return {"tieni":{k :c .isChecked ()for k ,c in self .check_punt .items ()},
        "fine_riga":self .check_fine_riga .isChecked ()}
    def punteggiatura_cambiata (self ,*argomenti ):
        self .impostazioni .setValue ("punteggiatura",json .dumps (self .punteggiatura_corrente ()))
    def carica_punteggiatura (self ):
        try :
            dati =json .loads (self .impostazioni .value ("punteggiatura","{}"))
        except Exception :
            dati ={}
        tieni =dati .get ("tieni",{})
        for chiave ,casella in self .check_punt .items ():
            casella .blockSignals (True )
            casella .setChecked (bool (tieni .get (chiave ,True )))
            casella .blockSignals (False )
        self .check_fine_riga .blockSignals (True )
        self .check_fine_riga .setChecked (bool (dati .get ("fine_riga",False )))
        self .check_fine_riga .blockSignals (False )
    def imposta_punteggiatura (self ,preset ):
        if preset =="shorts":
            tieni ={"domanda":True ,"esclamativo":True }
        elif preset =="niente":
            tieni ={}
        else :
            tieni ={k :True for k in self .check_punt }
        for chiave ,casella in self .check_punt .items ():
            casella .setChecked (tieni .get (chiave ,False ))
        self .check_fine_riga .setChecked (preset =="fine")
    def regole_glossario (self ):
        try :
            dati =json .loads (self .impostazioni .value ("glossario","[]"))
            return [(str (a ),str (b ))for a ,b in dati ]
        except Exception :
            return []
    def modifica_glossario (self ):
        dialogo =DialogoGlossario (self .regole_glossario (),self )
        if dialogo .exec ():
            self .impostazioni .setValue ("glossario",json .dumps (dialogo .regole ()))
            self .imposta_stato (f"Glossario salvato: {len (dialogo .regole ())} regole.")
    def applica_glossario_aperta (self ):
        t ,_ ,blocchi =self .corrente ()
        if t is None :
            return
        regole =self .regole_glossario ()
        if not regole :
            self .imposta_stato ("Il glossario e' vuoto: aggiungi delle regole da Strumenti.",
            errore =True )
            return
        self .salva_per_annulla ()
        n =applica_regole_ai_blocchi (blocchi ,regole )
        if n :
            t ["modificata"]=True
        self .mostra ()
        self .imposta_stato (f"Glossario applicato: {n } righe corrette.")
    def trova_sostituisci (self ):
        t ,_ ,_ =self .corrente ()
        if t is None :
            self .imposta_stato ("Prima trascrivi qualcosa.",errore =True )
            return
        def esegui (cerca ,sostituisci ,maiuscole ):
            t2 ,_ ,blocchi =self .corrente ()
            self .salva_per_annulla ()
            n =sostituisci_in_blocchi (blocchi ,cerca ,sostituisci ,maiuscole )
            if n :
                t2 ["modificata"]=True
                self .mostra ()
            return n
        DialogoTrovaSostituisci (esegui ,self ).exec ()
    def menu_tabella (self ,posizione ):
        riga =self .tabella .rowAt (posizione .y ())
        if riga >=0 :
            self .menu_modifica (riga ,self .tabella .viewport ().mapToGlobal (posizione ))
    def riga_selezionata (self ,riga ,colonna ,riga_prec ,colonna_prec ):
        if self ._sync or self ._popolando or riga <0 :
            return
        _ ,_ ,blocchi =self .corrente ()
        if riga <len (blocchi ):
            self ._riga_attiva =riga
            if hasattr (self ,"schede")and self .schede .currentIndex ()==0 :
                self .anteprima .vai_a (blocchi [riga ][0 ])
            self .anteprima .imposta_testo (blocchi [riga ][2 ])
            self .timeline .imposta_selezione (riga )
            self .timeline .imposta_tempo (blocchi [riga ][0 ],segui =False )
            self .aggiorna_editor_preview (forza =True )
    def su_posizione_video (self ,secondi ):
        timeline_visibile =hasattr (self ,"schede")and self .schede .currentIndex ()==0
        if timeline_visibile :
            self .timeline .imposta_tempo (secondi ,segui =self .tl_segui )
            self .aggiorna_editor_preview ()
        _ ,_ ,blocchi =self .corrente ()
        riga =blocco_attivo (blocchi ,secondi )
        if riga ==self ._riga_attiva :
            return
        self ._riga_attiva =riga
        if timeline_visibile :
            self .timeline .imposta_selezione (riga ,scorri =False )
        self .anteprima .imposta_testo (blocchi [riga ][2 ]if riga >=0 else "")
        self .aggiorna_etichetta_blocco ()
        if riga >=0 and self .tabella .state ()!=QAbstractItemView .State .EditingState :
            self ._sync =True
            try :
                self .tabella .setCurrentCell (riga ,2 )
                self .tabella .scrollToItem (self .tabella .item (riga ,2 ))
            finally :
                self ._sync =False
    def stile_ass_salvato (self ):
        try :
            return dict (STILE_ASS_BASE ,**json .loads (self .impostazioni .value ("stile_ass","{}")))
        except Exception :
            return dict (STILE_ASS_BASE )
    def chiedi_stile (self ,titolo ):
        dialogo =DialogoStileAss (self .stile_ass_salvato (),titolo ,self )
        if not dialogo .exec ():
            return None
        stile =dialogo .stile ()
        self .impostazioni .setValue ("stile_ass",json .dumps (stile ))
        return stile
    def contenuto_ass (self ,t ,versione ,blocchi ,stile ):
        return genera_ass (blocchi ,t ["segmenti"]if versione ==0 else None ,stile )
    def avvia_lavoro (self ,funzione ,alla_fine ,in_errore =None ):
        lavoro =Esecutore (funzione )
        lavoro .messaggio .connect (self .scrivi_log )
        lavoro .progresso .connect (self .imposta_progresso )
        lavoro .finito .connect (alla_fine )
        lavoro .errore .connect (in_errore or self .su_errore )
        lavoro .finished .connect (lambda :QTimer .singleShot (200 ,self .pulisci_lavori ))
        self .lavori .append (lavoro )
        lavoro .start ()
    def pulisci_lavori (self ):
        for lavoro in list (self .lavori ):
            if lavoro .isFinished ():
                lavoro .wait ()
                self .lavori .remove (lavoro )
    def esporta_ass (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        if e_clip_vuota (t ):
            self .imposta_stato ("Prima trascrivi la clip: non ci sono ancora sottotitoli.",errore =True )
            return
        stile =self .stile_ass_salvato ()
        predefinito =str (self .percorso_srt (t ,versione ).with_suffix (".ass"))
        percorso ,_ =QFileDialog .getSaveFileName (
        self ,"Esporta ASS",predefinito ,"Sottotitoli stilizzati (*.ass)")
        if percorso :
            if not self ._prova_a_salvare (percorso ,self .contenuto_ass (t ,versione ,blocchi ,stile )):
                return
            self .imposta_stato (f"Esportato: {Path (percorso ).name }")
    def _predefinito_esporta (self ,nome_file ,cartella_video ):
        modo =self .valore_imp ("cartella_modo")
        cartella =str (cartella_video )
        if modo =="ultima":
            ultima =str (self .impostazioni .value ("cartella_esporta","")or "")
            if ultima and Path (ultima ).is_dir ():
                cartella =ultima
        elif modo =="fissa":
            fissa =self .valore_imp ("cartella_fissa")
            if fissa and Path (fissa ).is_dir ():
                cartella =fissa
        return str (Path (cartella )/nome_file )
    def _ricorda_cartella (self ,percorso ):
        self .impostazioni .setValue ("cartella_esporta",str (Path (percorso ).parent ))
    def esporta_video (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        if e_clip_vuota (t ):
            self .imposta_stato ("Prima trascrivi la clip: non ci sono ancora sottotitoli.",errore =True )
            return
        if self ._esporta_attivo :
            self .imposta_stato ("C'e' gia' un'esportazione in corso.",errore =True )
            return
        video =t ["video"]
        if not Path (video ).exists ():
            self .imposta_stato ("Il video originale non si trova piu' dove era.",errore =True )
            return
        stile =self .stile_ass_salvato ()
        predefinito =self ._predefinito_esporta (Path (video ).stem +"_sottotitoli.mp4",
        Path (video ).parent )
        percorso ,_ =QFileDialog .getSaveFileName (self ,"Salva il video",predefinito ,
        "Video (*.mp4)")
        if not percorso :
            return
        if Path (percorso ).suffix .lower ()!=".mp4":
            percorso +=".mp4"
        try :
            stesso_file =Path (percorso ).resolve ()==Path (video ).resolve ()
        except OSError :
            stesso_file =False
        if stesso_file :
            self .imposta_stato ("Scegli un nome diverso da quello del video originale.",errore =True )
            return
        self ._ricorda_cartella (percorso )
        contenuto =self .contenuto_ass (t ,versione ,blocchi ,stile )
        self ._esporta_attivo =True
        self .aggiorna_chiudi ()
        if hasattr (self ,"bottone_esporta_tl"):
            self .bottone_esporta_tl .setEnabled (False )
            self .barra_tl .setRange (0 ,100 )
            self .barra_tl .setValue (0 )
            self .barra_tl .setVisible (True )
        self .imposta_stato ("Esportazione video in corso...")
        self .barra .setRange (0 ,100 )
        self .barra .setValue (0 )
        def finito (r ):
            self .imposta_stato (f"Video creato: {Path (r ).name }")
            self ._fine_esportazione (nascondi_stato =False )
        opzioni ={"encoder":self .valore_imp ("encoder"),"crf":self .valore_imp ("crf"),
        "preset":self .valore_imp ("preset_video")}
        self .avvia_lavoro (
        lambda msg ,prog :brucia_sottotitoli (video ,contenuto ,percorso ,msg ,prog ,opzioni ),
        finito ,self .errore_esportazione )
    def _fine_esportazione (self ,nascondi_stato =True ):
        self ._esporta_attivo =False
        if hasattr (self ,"barra_tl"):
            self .barra_tl .setVisible (False )
        if hasattr (self ,"bottone_esporta_tl"):
            t ,_ ,_ =self .corrente ()
            self .bottone_esporta_tl .setEnabled (t is not None and not e_clip_vuota (t ))
        self .aggiorna_chiudi ()
    def rileva_silenzi_aperta (self ):
        t ,_ ,_ =self .corrente ()
        if t is not None :
            video =t ["video"]
        else :
            video ,_ =QFileDialog .getOpenFileName (
            self ,"Scegli il video","",
            "Video e audio (*.mp4 *.mov *.mkv *.avi *.webm *.mp3 *.wav *.m4a)")
        if not video or not Path (video ).exists ():
            return
        dialogo =DialogoSilenzi (self )
        if not dialogo .exec ():
            return
        soglia ,durata ,cosa =dialogo .valori ()
        base =str (Path (video ).with_suffix (""))
        percorso ,_ =QFileDialog .getSaveFileName (
        self ,"Salva l'elenco",base +("_silenzi.csv"if cosa =="silenzi"else "_parlato.csv"),
        "CSV (*.csv)")
        if not percorso :
            return
        def lavoro (messaggio ,progresso ):
            intervalli =rileva_silenzi (video ,soglia ,durata ,cosa ,messaggio )
            scrivi_csv_intervalli (intervalli ,percorso )
            return len (intervalli )
        self .imposta_stato ("Cerco i silenzi...")
        self .avvia_lavoro (lavoro ,lambda n :self .imposta_stato (
        f"Trovati {n } intervalli, salvati nel file CSV."))
    def esporta_srt (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        if e_clip_vuota (t ):
            self .imposta_stato ("Prima trascrivi la clip: non ci sono ancora sottotitoli.",errore =True )
            return
        proposto =self .percorso_srt (t ,versione )
        percorso ,_ =QFileDialog .getSaveFileName (
        self ,"Esporta SRT",self ._predefinito_esporta (proposto .name ,proposto .parent ),
        "Sottotitoli (*.srt)")
        if not percorso :
            return
        if Path (percorso ).suffix .lower ()!=".srt":
            percorso +=".srt"
        if not self ._prova_a_salvare (percorso ,testo_srt (blocchi )):
            return
        self ._segna_salvata (t )
        self ._ricorda_cartella (percorso )
        self .imposta_stato (f"Esportato: {Path (percorso ).name }")
    def esporta_testo (self ):
        t ,versione ,blocchi =self .corrente ()
        if t is None :
            return
        if e_clip_vuota (t ):
            self .imposta_stato ("Prima trascrivi la clip: non ci sono ancora sottotitoli.",errore =True )
            return
        predefinito =str (self .percorso_srt (t ,versione ).with_suffix (".txt"))
        percorso ,_ =QFileDialog .getSaveFileName (
        self ,"Esporta testo",predefinito ,"Testo (*.txt)")
        if percorso :
            if not self ._prova_a_salvare (percorso ,"\n".join (b [2 ]for b in blocchi )):
                return
            self .imposta_stato (f"Esportato: {Path (percorso ).name }")
    def copia_testo (self ):
        _ ,_ ,blocchi =self .corrente ()
        QApplication .clipboard ().setText ("\n".join (b [2 ]for b in blocchi ))
        self .imposta_stato ("Testo copiato negli appunti.")
    def _prova_a_salvare (self ,percorso ,contenuto ):
        try :
            scrivi_sicuro (percorso ,contenuto )
            return True
        except OSError as e :
            self .imposta_stato (f"Salvataggio non riuscito: {e }",errore =True )
            return False
    def _segna_salvata (self ,t ):
        if not hasattr (self ,"_salvate"):
            self ._salvate ={}
        self ._salvate [id (t )]=json .dumps (t ,sort_keys =True )
    def _modifiche_non_salvate (self ):
        salvate =getattr (self ,"_salvate",{})
        return any (t .get ("modificata")and salvate .get (id (t ))!=json .dumps (t ,sort_keys =True )
        for t in self .trascrizioni )
    def closeEvent (self ,evento ):
        if self ._modifiche_non_salvate ():
            risposta =QMessageBox .question (
            self ,"Modifiche non salvate",
            "Ci sono modifiche non salvate. Chiudere lo stesso?")
            if risposta !=QMessageBox .StandardButton .Yes :
                evento .ignore ()
                return
        self .coda .clear ()
        self .anteprima .ferma ()
        if MULTIMEDIA :
            _segno_anteprima (False )
        ferma_processi ()
        for lavoro in [self .lavoro ]+list (self .lavori ):
            if lavoro is not None and lavoro .isRunning ():
                if not lavoro .wait (5000 ):
                    lavoro .terminate ()
                    lavoro .wait (2000 )
        super ().closeEvent (evento )
def _attiva_log_errori ():
    import faulthandler
    import traceback
    percorso =Path (FILE_LOG_ERRORI )
    try :
        file =open (percorso ,"a",encoding ="utf-8",buffering =1 )
    except OSError :
        return
    faulthandler .enable (file =file ,all_threads =True )
    def gestore (tipo ,valore ,tb ):
        file .write ("".join (traceback .format_exception (tipo ,valore ,tb ))+"\n")
        sys .__excepthook__ (tipo ,valore ,tb )
    sys .excepthook =gestore
    globals ()["_FILE_LOG"]=file
if __name__ =="__main__":
    _attiva_log_errori ()
    import multiprocessing
    multiprocessing .freeze_support ()
    if sys .argv [1 :3 ]==["-m","demucs"]:
        from demucs .separate import main as demucs_main
        demucs_main (sys .argv [3 :])
        sys .exit (0 )
    try :
        import ctypes
        ctypes .windll .shell32 .SetCurrentProcessExplicitAppUserModelID ("vocalis.app")
    except Exception :
        pass
    app =QApplication (sys .argv )
    if os .path .isfile (risorsa ("vocalis.ico")):
        app .setWindowIcon (QIcon (risorsa ("vocalis.ico")))
    app .setApplicationName (NOME_APP )
    app .setApplicationDisplayName (NOME_APP )
    finestra =Finestra ()
    finestra .show ()
    if ANTEPRIMA_SPENTA_PER_CRASH :
        avviso =("L'ultima volta l'app si e' chiusa di colpo con l'anteprima video in uso: "
        "l'ho disattivata. La timeline funziona lo stesso. Per riattivarla: "
        "set SOTTOTITOLI_ANTEPRIMA=1  e poi  python vocalis.py")
        finestra .scrivi_log (avviso )
        finestra .imposta_stato (avviso ,errore =True )
    sys .exit (app .exec ())
