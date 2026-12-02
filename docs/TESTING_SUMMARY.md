# Testing Summary

Automated tests are in `tests/test_server.py` and run with `python3 -m unittest discover -s tests -v`.

Coverage includes:

- POST create with Base64 media content;
- GET collection search;
- GET individual record;
- PUT metadata update;
- DELETE record and file;
- translation response contract;
- Python compilation for the local adapter and Azure Function.

Before submission, repeat the same CRUD checks against the deployed Logic Apps URL and record the result in the video. Add a browser check for Blob media playback and a failure check for a missing record.
