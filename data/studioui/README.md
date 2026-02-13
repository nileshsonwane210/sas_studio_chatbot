# Project Organization
---
- Organization will change as this project evolves - all suggestions welcome!
- All tests reside in studio/tests.
- Need to get the baseurl, userid, and password set up in the .env file or playwright.config.ts;for now they are included in the tests

# Running tests locally
---
1. Run the tests via command line:
    - From the root directory: python -m pytest -v  tests/test_run_query_code.py --html=report.html 
      or add options like python -m pytest -v  tests/test_run_query_code.py --debug --headed  --html=report2.html 
    - You can call the html report anything you want; it doesn't have to be report.html
    - You can run your tests from anywhere in the directory and send the html report to anywhere in the directory, but the test container will run from the root of the repository so it's often best to mimic that behavior when testing locally

# Dos and Don'ts
---
**Do:**
- Add custom environment variables in src/.env to run tests locally
- Remove any userids and passwords you added to the .env file prior to merging (to be removed)


**Don't:**
- Hardcode userids and passwords in *any* files. (this is TBD - currently the sassrv/Go4thsas user id is hard coded in each test file)

# Confluence Page
---
https://rndconfluence.sas.com/display/~amdavi/Playwright+UI+Automation+with+SAS9+Web+Clients
