import inspect
import logging

from reportportal_client import RPLogger, RPLogHandler



class Log:

    @staticmethod
    def loggen(class_name=None):
        """this method is for logging purpose
        Args:
            class_name : optional
        Returns: Logger            
        """
        # for handler in logging.root.handlers[:]:
        #     logging.root.removeHandler(handler)

        # logging.basicConfig(filename='automation.log',
        #                     format='%(asctime)s - %(name)s - %(levelname)s: %(message)s',
        #             datefmt='%m/%d/%Y %I:%M:%S %p')

        # logger = logging.getLogger(class_name)       

        # logger.setLevel(logging.DEBUG)

        # return logger
    #     logging.setLoggerClass(RPLogger)
    #     logger = logging.getLogger(__name__)
    #     logger.setLevel(logging.DEBUG)
    #     # Create handler for Report Portal.
    #     rp_handler = RPLogHandler(request.node.config.py_test_service)
    #     # Set INFO level for Report Portal handler.
    # rp_handler.setLevel(logging.INFO)
    # return logger

        logger = logging.getLogger(__name__)
        logger.setLevel(logging.DEBUG)
        logging.setLoggerClass(RPLogger)
        return logger
    

    def save_screenshot_reportportal(image_name):
        "Method to save image to ReportPortal"
        try:
            with open('./screenshots/'+image_name+'.png', "rb") as fh:
                image = fh.read()
    
            Log.loggen().info(
                image_name,
                attachment={
                    "data": image,
                    "mime": "application/octet-stream"
                },
            )
        except Exception as e:
            print("Exception when trying to save screenshot to reportportal: %s" %str(e))


    def save_video_reportportal(video_name):
        "Method to save image to ReportPortal"
        try:
            with open(video_name, "rb") as fh:
                video = fh.read()
    
            Log.loggen().info(
                video_name,
                attachment={
                    "data": video,
                    "mime": "video/webm"
                },
            )
        except Exception as e:
            print("Exception when trying to save screenshot to reportportal: %s" %str(e))