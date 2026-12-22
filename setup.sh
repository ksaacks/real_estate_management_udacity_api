# Auth0 Public Configuration
export AUTH0_DOMAIN="fsndks.us.auth0.com"
export ALGORITHMS="RS256"
export API_AUDIENCE="REM_Udacity_api"
export AUTH0_CLIENT_ID="cdzaqsLOsqREILztQRQEMIF2WrhEvDKI"

# Local Database Configuration
export SQLALCHEMY_DATABASE_URI="postgresql://postgres@localhost:5432/rem_db"
export TEST_DATABASE_URL="postgresql://postgres@localhost:5432/rem_db_test"

# Role JWTs for Testing (replace with fresh tokens before running test_app.py)
export MANAGER_TOKEN="<INSERT_MANAGER_JWT_TOKEN>"
export AGENT_TOKEN="<INSERT_AGENT_JWT_TOKEN>"