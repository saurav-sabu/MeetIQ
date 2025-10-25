import sys
import os
import traceback

def error_message_details(error: Exception, error_detail: sys) -> str:
    """
    Extracts detailed error message information for debugging.

    Args:
        error (Exception): The raised exception object.
        error_detail (sys): The sys module to access traceback details.

    Returns:
        str: Formatted string with script name, line number, and error message.
    """
    exc_type, exc_value, exc_tb = error_detail.exc_info()
    if exc_tb is None:
        return f"Error: {str(error)} (no traceback available)"
    
    file_name = os.path.basename(exc_tb.tb_frame.f_code.co_filename)
    line_number = exc_tb.tb_lineno
    error_message = (
        f"Error occurred in script [{file_name}] "
        f"at line [{line_number}]: {str(error)}"
    )
    return error_message


class MeetIQException(Exception):
    """
    Custom exception class for handling errors in the MeetIQ backend.
    Provides detailed traceback info and consistent logging format.
    """

    def __init__(self, error_message: str, error_detail: sys):
        # Create a detailed formatted message
        detailed_message = error_message_details(error_message, error_detail)
        super().__init__(detailed_message)
        self.error_message = detailed_message

    def __str__(self):
        return self.error_message

    def __repr__(self):
        return MeetIQException.__name__.str()
