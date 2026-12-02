cd /home/user/Paresh
pip install -q -r requirements.txt > /tmp/claude-0/-home-user-Paresh/af79c023-bb76-503f-939c-616b1ce2d6d6/scratchpad/pip.log 2>&1; echo "pip exit $?"
export UMIYA_DATA_DIR=/tmp/claude-0/-home-user-Paresh/af79c023-bb76-503f-939c-616b1ce2d6d6/scratchpad/cicache
timeout 3000 python -m pytest tests -q --no-header --cov=src --cov=scripts --cov=r2 --cov=app --cov-report=json:audit_workspace/mech/coverage.json --cov-report= > audit_workspace/mech/pytest_baseline_full.txt 2>&1
echo "pytest exit $?"
tail -60 audit_workspace/mech/pytest_baseline_full.txt > audit_workspace/mech/pytest_baseline.txt
