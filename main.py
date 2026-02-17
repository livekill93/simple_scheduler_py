"""Entry point for Scheduler application.

This is a linear timeline-based desktop scheduler.
NOT a widget. NOT a calendar grid.
"""

from main_scheduler import SchedulerApp


if __name__ == '__main__':
    app = SchedulerApp()
    app.run()


