#!/usr/bin/env bash
# create-issues.sh — Mostra offline o crea le 10 issue del MVP (GitHub #15-#26).

set -euo pipefail

readonly script_name="${0##*/}"
body_file=''
created_count=0

usage() {
    printf 'Utilizzo (da Git Bash):\n'
    printf '  bash %s OWNER/REPOSITORY          # Anteprima offline (predefinita)\n' "$script_name"
    printf '  bash %s OWNER/REPOSITORY --apply  # Verifica e crea le issue\n' "$script_name"
    printf '  bash %s --help                    # Mostra questo aiuto\n' "$script_name"
    printf '\nSolo --apply usa gh e contatta GitHub.\n'
    printf 'La verifica di accesso in lettura non garantisce il permesso di creare issue.\n'
    printf 'Ripetere --apply può creare duplicati. Le issue già create non vengono annullate.\n'
}

fail() {
    printf 'Errore: %s\n' "$1" >&2
    exit 1
}

usage_error() {
    printf 'Errore: %s\n\n' "$1" >&2
    usage >&2
    exit 2
}

valid_repository() {
    local LC_ALL=C
    local pattern='^[A-Za-z0-9]+(-[A-Za-z0-9]+)*/[A-Za-z0-9._-]+$'
    local owner=${1%%/*}
  
    [[ "$1" =~ $pattern && "$owner" != . && "$owner" != .. ]] &&
        (( ${#owner} <= 39 ))
}

cleanup() {
    local status=$?
    trap - EXIT
    trap '' INT TERM
  
    if [[ -n "$body_file" ]] && ! rm -f -- "$body_file"; then
        printf 'Errore: impossibile rimuovere il file temporaneo: %s\n' "$body_file" >&2
        if (( status == 0 )); then
            status=1
        fi
    fi
  
    exit "$status"
}

report_partial() {
    printf 'Creazioni confermate: %d. Le issue già create non vengono annullate.\n' \
        "$created_count" >&2
    printf 'Controlla il repository prima di riprovare: ripetere --apply può creare duplicati.\n' >&2
}

terminate() {
    printf '\nInterruzione ricevuta (%s).\n' "$1" >&2
    report_partial
    exit "$2"
}

verify_repository_access() {
    command -v gh >/dev/null 2>&1 ||
        fail 'gh non è disponibile nel PATH di Git Bash.'
  
    export GH_PROMPT_DISABLED=1
    export GH_NO_UPDATE_NOTIFIER=1
    export GH_NO_EXTENSION_UPDATE_NOTIFIER=1
  
    gh auth status --hostname github.com ||
        fail 'Verifica della sessione gh su github.com non riuscita.'
    gh repo view "$repository" >/dev/null ||
        fail "Impossibile verificare l'accesso in lettura al repository $repository."
}

issue() {
    local id=$1 title=$2 description=$3 criteria=$4 dependencies=$5
    local body
  
    printf -v body '# %s\n\nID interno: %s\n\n## Descrizione\n%s\n\n## Criteri di accettazione\n%s\n\n## Dipendenze\n%s\n' \
        "$title" "$id" "$description" "$criteria" "$dependencies"
  
    if [[ "$mode" == preview ]]; then
        printf '\n========== %s ==========\n\n%s' "$id" "$body"
        return
    fi
  
    if ! printf '%s' "$body" > "$body_file"; then
        printf 'Errore: scrittura del body non riuscita per «%s». Elaborazione interrotta.\n' "$title" >&2
        report_partial
        exit 1
    fi
  
    printf '\nCreazione %s: %s\n' "$id" "$title"
    if ! gh issue create --repo "$repository" --title "$title" --body-file "$body_file"; then
        printf 'Errore: creazione non confermata per «%s». Elaborazione interrotta al primo errore.\n' "$title" >&2
        report_partial
        exit 1
    fi
    created_count=$((created_count + 1))
}

if [[ $# -eq 1 && "$1" == --help ]]; then
    usage
    exit 0
fi

if (( $# < 1 || $# > 2 )); then
    usage_error 'Fornire OWNER/REPOSITORY e, facoltativamente, --apply.'
fi

mode=preview
if (( $# == 2 )); then
    [[ "$2" == --apply ]] ||
        usage_error "L'unico flag ammesso dopo OWNER/REPOSITORY è --apply."
    mode=apply
fi

valid_repository "$1" ||
    usage_error 'Usare un OWNER/REPOSITORY valido, senza host o slash aggiuntivi.'

readonly mode
readonly repository="github.com/$1"

printf 'Destinazione: %s\n\n' "$repository"
usage

if [[ "$mode" == apply ]]; then
    printf '\nModalità: applicazione. Le issue verranno create in ordine dopo le verifiche.\n'
    trap cleanup EXIT
    trap 'terminate INT 130' INT
    trap 'terminate TERM 143' TERM
  
    verify_repository_access
    body_file=$(mktemp) ||
        fail 'Impossibile creare il file temporaneo per i body.'
else
    printf '\nModalità: anteprima offline. Nessuna issue verrà creata.\n'
fi

# Issue #15 - Creare la memoria di progetto per OpenCode (COMPLETATA - ignorare)
printf '[IGNORATO] Issue #15 "Creare la memoria di progetto per OpenCode" già completata.\n\n'

# Issue #16 - Modello del mondo e delle isole
issue '#16' 'Modello del mondo e delle isole' \
    'Definire lo stato del mondo e i dati delle isole.' \
    'Il modello rappresenta coordinate, dimensioni, spostamenti, variazioni, seed, guscio e ordine di creazione.' \
    ''

# Issue #17 - Configurazione del mondo e del nucleo
issue '#17' 'Configurazione del mondo e del nucleo' \
    'Rendere configurabili la mappa, il nucleo e i tre gusci.' \
    'Il master modifica dimensioni orizzontali, raggio e limiti; la collisione del nucleo è attiva di default e disattivabile.' \
    '#15, #16.'

# Issue #18 - Creazione e modifica delle isole
issue '#18' 'Creazione e modifica delle isole' \
    'Implementare i flussi di inserimento e modifica.' \
    'Il master imposta nome, posizione, dimensioni, spostamento, variazioni, seed e guscio; gli input non validi non vengono applicati.' \
    '#15, #16, #17.'

# Issue #19 - Proiezioni sincronizzate della mappa (DA DEFINIRE)
issue '#19' 'Proiezioni sincronizzate della mappa' \
    'Mostrare lo stesso stato nelle viste frontale e dall\'alto.' \
    "Le due viste mostrano sagome dimensionate e nominate, nucleo centrato e cerchi guida attivabili." \
    '#15, #16, #18.'

# Issue #20 - Avanzamento del turno e casualità con seed
issue '#20' 'Avanzamento del turno e casualità con seed' \
    'Calcolare lo spostamento per asse a ogni avanzamento manuale.' \
    'Un clic vale un turno; variazioni e seed sono per isola; lo stesso stato iniziale produce la stessa sequenza.' \
    '#15, #16.'

# Issue #21 - Vincoli dei gusci e passaggio ai bordi
issue '#21' 'Vincoli dei gusci e passaggio ai bordi' \
    'Vincolare il centro al guscio e applicare il passaggio orizzontale.' \
    "L'isola prova a scorrere sul confine o resta ferma; riappare dal lato opposto solo se l'arrivo è valido." \
    '#16, #19, #20.'

# Issue #22 - Collisioni e deviazione delle isole (DA DEFINIRE)
issue '#22' 'Collisioni e deviazione delle isole' \
    'Impedire sovrapposizioni e risolvere le deviazioni.' \
    "La minore cerca il punto libero più vicino e mantiene il lato; a pari volume precede la prima creata; il nucleo blocca solo se attivo." \
    '#17, #20, #21.'

# Issue #23 - Fasci grafici attorno alle sagome (DA DEFINIRE)
issue '#23' 'Fasci grafici attorno alle sagome' \
    'Tracciare un fascio dal nucleo a ogni isola in ciascuna vista.' \
    "Se il tratto diretto è ostruito e un percorso esiste, il fascio aggira le altre sagome con il percorso più breve; non influenza il movimento." \
    '#18, #22.'

# Issue #24 - Storico e linea del tempo in sola lettura
issue '#24' 'Storico e linea del tempo in sola lettura' \
    'Registrare e consultare gli stati dei turni.' \
    "Coordinate, dimensioni e isole presenti sono visibili per turno in entrambe le viste; solo il presente consente modifica e avanzamento." \
    '#18, #21, #22, #23.'

# Issue #25 - Salvataggio, apertura e scambio del mondo
issue '#25' 'Salvataggio, apertura e scambio del mondo' \
    'Usare un file locale per mondo, valido anche per importazione ed esportazione.' \
    "La riapertura conserva impostazioni, turno e storico e riprende la stessa sequenza; un file illeggibile non sostituisce il mondo aperto." \
    '#21, #23, #24.'

# Issue #26 - Verifica dei flussi MVP su Windows
issue '#26' 'Verifica dei flussi MVP su Windows' \
    'Copertura target >80% per la suite di test.' \
    'Assicurarsi che tutti i casi limite, boundary conditions e error handling siano coperti.' \
    ''

if [[ "$mode" == apply ]]; then
    printf '\nApplicazione completata: %d issue create in %s.\n' "$created_count" "$repository"
    printf 'Ripetere --apply può creare duplicati.\n'
else
    printf '\nAnteprima completata: nessuna issue creata. Usa --apply per applicare.\n'
fi
