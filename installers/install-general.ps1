[CmdletBinding(SupportsShouldProcess)] param([ValidateSet('github-copilot','codex')][string]$Agent='github-copilot',[switch]$DryRun)
$ErrorActionPreference='Stop'
$items=@(
 @{Source='LukeTsengTW/windows-powershell-agent-skill';Skill=$null;Label='Windows PowerShell'},
 @{Source='obra/superpowers';Skill='writing-plans';Label='Writing Plans'}, @{Source='obra/superpowers';Skill='executing-plans';Label='Executing Plans'}, @{Source='obra/superpowers';Skill='systematic-debugging';Label='Systematic Debugging'}, @{Source='obra/superpowers';Skill='verification-before-completion';Label='Verification Before Completion'}, @{Source='obra/superpowers';Skill='test-driven-development';Label='Test-Driven Development'}, @{Source='obra/superpowers';Skill='requesting-code-review';Label='Requesting Code Review'}, @{Source='obra/superpowers';Skill='receiving-code-review';Label='Receiving Code Review'} )
Write-Host "Global installation plan: $($items.Count) skill(s), agent=$Agent"
$items | % { Write-Host " - $($_.Label): $($_.Source)$(if($_.Skill){" --skill $($_.Skill)"}) -g -a $Agent" }
if($DryRun){Write-Host 'DryRun: no installation performed.'; exit 0}; if(-not (Read-Host 'Proceed? Type YES') -eq 'YES'){throw 'Installation cancelled.'}
foreach($i in $items){$args=@('skills','add',$i.Source);if($i.Skill){$args+=@('--skill',$i.Skill)};$args+=@('-g','-a',$Agent);try{& npx @args;if($LASTEXITCODE -ne 0){throw "exit code $LASTEXITCODE"}}catch{Write-Error "FAILED $($i.Label): $_";throw}}
