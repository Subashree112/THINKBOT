from . import auth, aptitude, debug, lessons, mock_tests, progress, tutor

ALL_ROUTERS = [
    auth.router,
    aptitude.router,
    lessons.router,
    debug.router,
    tutor.router,
    mock_tests.router,
    progress.router,
]
