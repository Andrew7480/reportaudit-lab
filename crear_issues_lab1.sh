#!/bin/bash
# Salir inmediatamente si algún comando falla
set -e
echo " 1. Creando el Milestone..."
M="Lab 1 - Secure supply chain"
gh api "repos/{owner}/{repo}/milestones" -f title="$M" \
-f description="Laboratorio 1 de Calidad de Software: Partes G a T" --jq .html_url
echo " 2. Creando etiquetas (labels)..."
gh label create security --color B60205 --description "Security finding or control" --force
gh label create ci --color 1D76DB --description "Pipeline and automation" --force
gh label create dependencies --color 0366D6 --description "Third-party dependencies" --force
gh label create supply-chain --color 5319E7 --description "SBOM, provenance and releases" --force
echo " 3. Definiendo la función de automatización..."
nuevo() {
gh issue create --milestone "$M" --assignee "@me" --title "$1" --label "$2" --body "$3"
}
echo " 4. Generando los 13 Issues de auditoría..."
nuevo "Adopt an international pull request template" "documentation" \
"Lab 1, step G.4. Done when .github/PULL_REQUEST_TEMPLATE.md is in main and new pull requests open with it. Closed by
its PR."
nuevo "Run SAST (SonarQube Cloud and CodeQL) on every pull request" "ci,security" \
"Lab 1, steps G.5 to G.8. Done when both analyses run on every PR to main and are required checks. Closed by its PR."
nuevo "Block insecure commits with a Semgrep pre-commit hook" "ci,security" \
"Lab 1, part H. Done when the hook configuration is in main and a blocked commit is documented. Closed by its PR."
nuevo "Enable Dependabot alerts and security updates" "ci,dependencies" \
"Lab 1, part I. Done when dependabot.yml is in main, alerts and security updates are on and the first alert is
analysed. Closed manually after step I.3."
nuevo "Remediate the findings of the security audit" "security" \
"Lab 1, part M. Done when every SAST and secret finding is fixed in the code and the credential rotation is declared.
Keep exploit details out of public issues until the fix is merged (coordinated disclosure). Closed by its PR."
nuevo "Upgrade the vulnerable dependencies" "dependencies,security" \
"Lab 1, step M.5. Done when the Dependabot security update is merged and its alerts are closed. Closed by the linked
Dependabot PR."
nuevo "Publish the audit log and the before/after evidence" "documentation" \
"Lab 1, part N. Done when the lab log and every evidence file are in main. Closed by its PR."
nuevo "Detect ReportAudit credentials in the whole Git history" "ci,security" \
"Lab 1, part O. Done when a custom Gitleaks rule finds them and the rotated ones are baselined. Closed by its PR."
nuevo "Make SCA and secret scanning required checks on main" "ci,security" \
"Lab 1, part P. Done when pip-audit and Gitleaks are required checks, push protection is on and a failing gate is
documented. Closed manually after step P.4."
nuevo "Publish a security policy and a private vulnerability reporting channel" "documentation,security" \
"Lab 1, part Q. Done when SECURITY.md is in main, private reporting is on and the disclosure drill is documented.
Closed manually after step Q.3."
nuevo "Release v1.0.0 with an SBOM and signed provenance" "supply-chain" \
"Lab 1, part R. Done when release v1.0.0 exists and its attestations verify. Closed manually after step R.3."
nuevo "Measure supply-chain maturity with OpenSSF Scorecard" "ci,supply-chain" \
"Lab 1, part S. Done when Scorecard runs on main and its results are interpreted in the lab log. Closed by its PR."
nuevo "Build the CRA evidence index" "documentation,supply-chain" \
"Lab 1, part T. Done when every row of the evidence index links to a verifiable piece of evidence. Closed by its PR."
echo " ¡Proceso completado! Aquí tienes tu lista de Issues:"
gh issue list --milestone "$M"
echo " 5. Exportando el Backlog a la bitácora..." { echo; echo "## Backlog del laboratorio (Issues)"; echo echo "| Issue | Título | PR o evidencia de cierre |"; echo "|---|---|---|" gh issue list --milestone "$M" --state all --limit 50 --json number,title \ --jq 'sort_by(.number) | .[] | "| #\(.number) | \(.title) | |"' } >> docs/lab1-bitacora.md echo " Bitácora actualizada. Últimas líneas:" tail -16 docs/lab1-bitacora.md
