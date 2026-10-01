# Operational Guideline: Automated Deployment Verification & Rollback
**Document ID:** deployment_verification_guide
**Category:** DevOps & Release Management
**Tags:** deployment, release, canary, rollback, health_check

## 1. Objective
Ensure zero-downtime service rollouts through automated post-deployment smoke tests, canary health validation, and fast rollback triggers.

## 2. Canary Evaluation Protocol
1. **Canary Period:** Run canary deployments with 5% traffic for a minimum of 10 minutes.
2. **Success Criteria:**
   - HTTP 5xx error rate below 0.05%
   - Latency deviation within +10% of baseline
   - Memory and CPU consumption within stable operating bands
3. **Rollback Trigger:** If error rate spikes beyond 1% or latency increases by >50%, automatically abort the rollout and restore previous stable artifact.
