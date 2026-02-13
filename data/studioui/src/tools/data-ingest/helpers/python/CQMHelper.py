#!/usr/bin/env python
###############################################################################
# TODO
#
# This code has a dependency on Requests module
#       pip install requests
#
# Submit message to rabbit
#
# https://www.rabbitmq.com/tutorials/tutorial-one-python.html
# pip install pika --upgrade
# or..
# https://www.geeksforgeeks.org/get-post-requests-using-python/
# pip install requests
# ... don't need to install this. looks like it is installed
#
#  httpresponse.status_code = 400
#  httpresponse.text = {"error":"bad_request","reason":"[{key_missing,routing_key},\n {key_missing,properties},\n {key_missing,payload},\n {key_missing,payload_encoding}]"}
#
# body = {
#     'routing_key': 'cqmtestmetric'
#     , 'payload': 'addcqmtestmetric,status,CqmHelperPythonExample.20190719171852-0400---sleep2,20190719171852-0400,PASS,CqmHelperPythonExample.20190719171852-0400,19w21,Visual Forecasting,Visual Forecasting Microservices 8.4 for Viya 3.4,spaserver402.vpr.sas.com---spaserver201.vpr.sas.com'
#     , 'payload_encoding': 'string'
#     , 'properties': {}
# }


###############################################################################
# Imports
# NOTE: if "import requests" fails, run    pip install requests
###############################################################################

import sys, time, json, socket, re, os, atexit, traceback
#import logging, logging.config, getpass
from typing import Optional
from typing import Union

from datetime import datetime
from string import Template


# this may require a module add
import requests
#from requests.auth import HTTPBasicAuth

############################################################################
# Python wanted these defined at the global level not hidden in the class
# initialization
############################################################################
#    # static initialization of the logger - not per instance
#    logger = initializeLogger()
############################################################################
global globalShow;                          globalShow = False
global VERSION;                             VERSION = "2"

global REGEX_NORMALIZATION_PATTERN_FILE;    REGEX_NORMALIZATION_PATTERN_FILE = "NormalizationPatterns.txt"
global REGEX_NORMALIZATION_PATTERN_DIR;        REGEX_NORMALIZATION_PATTERN_DIR    = "../../helpers/shared"

global GLOBAL_TESTLEVEL_PATH;               GLOBAL_TESTLEVEL_PATH         = ""            # Blank is not a legal value
#global GLOBAL_TESTLEVEL_PATH;              GLOBAL_TESTLEVEL_PATH         = "**GLOBAL**"    # more easily recognizable when debugging

global MAX_ERROR_MESSAGE_SIZE;              MAX_ERROR_MESSAGE_SIZE        = 2000        # 2K max for error messages
#    global MAX_ERROR_MESSAGE_SIZE;             MAX_ERROR_MESSAGE_SIZE        = 20        # 20 byte max for error messages - force often

#global MAX_PAYLOAD_SIZE;                    MAX_PAYLOAD_SIZE              = 1_000    # 1K max - force often
#global MAX_PAYLOAD_SIZE;                   MAX_PAYLOAD_SIZE              = 10_000
#global MAX_PAYLOAD_SIZE;                   MAX_PAYLOAD_SIZE              = 100_000
global MAX_PAYLOAD_SIZE;                   MAX_PAYLOAD_SIZE              = 900_000

global PYTHON_HELPER;                       PYTHON_HELPER                 = "python"
global PYTHON_HELPER_VERSION_NUM;           PYTHON_HELPER_VERSION_NUM     = "1"
global SEQUENCE;                            SEQUENCE                      = 0

# python is not threaded so no need for a set - just a single instance reference
global globalActiveCQMHelper;               globalActiveCQMHelper         = None

global regExPatterns;                       regExPatterns                 = []
global normalize;                           normalize                     = True

############################################################################
############################################################################
def shutdownHook() -> None:
    global globalActiveCQMHelper

    if globalActiveCQMHelper is not None \
            and globalActiveCQMHelper.jsonPayload is not None \
            and len(globalActiveCQMHelper.jsonPayload) > 0:
        globalActiveCQMHelper.close()
        globalActiveCQMHelper = None

atexit.register(shutdownHook)

############################################################################
# This is an optional part of the helper implementation but if implemented
# it applies a series of RegEx patterns to the message to eliminate duplicates.
# if not handled by the helper it is handled in the broker, but this can
# greatly reduce the payload size of the CQM messages in the presence of
# many errors.
#
# In the java version this will read from a file or resource included in the
# distribution containing the regex patterns to apply.
############################################################################
def optionalNormalizeStep(message) -> str:
    global regExPatterns

    if regExPatterns is None:
        return message

    count = 0
    # apply regEx list to message
    for pattern in regExPatterns:
        if pattern is not None:
            try:
                message = pattern.apply(message)
                count = count + 1
            except:
                traceback.print_stack()
                raise

    return message


############################################################################
#
#I need to make this
#
#
# curl -i -X POST -H "Content-Type: application/json" 
#   --data-binary @C:\\Temp\\SampleJsonSchemaWithFailuresV2.1.json 
#   http://cqmweb.na.sas.com/SendToBroker?topic=cqm.test&logid=abc123
##
#or 
#
# curl --request POST --location --header 'Content-Type: application/json'  
#   'http://teemo.sas.com:5002/results/process_cqm_result' --data-row 'rawdata'
#
# call, the difference being not the endpoints, but the data being in an 
# external file or inline, when shells are invovled the file version is 
# preferable because we avoid all the extra escape nastiness
############################################################################
def KafkaHelper_write(msg, verbose, streamingOrOversized, verify) -> None:
    global globalActiveCQMHelper

    if globalActiveCQMHelper is None:
        return

    if globalActiveCQMHelper.topic is None:
        print("KafkaHelper.write called with undefined topic")
        if globalActiveCQMHelper.getVerbose():
            print(msg)
        return

    rawTopic=globalActiveCQMHelper.topic

    # route all oversized and streaming payloads to a dedicated topic
    if streamingOrOversized:
        rawTopic = rawTopic + '.streaming'

    # when verify is true, we write to cqmweb rather than directly to kafka
    writeDirectlyToKafka:bool = False if verify else True

    #hdrs = {}
    hdrs = { 'Content-Type': 'application/vnd.kafka.json.v2+json; charset=utf-8' }
    

    alt = False

    #@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    # send directly to kafka via REST call bypassing Marks webserver
    #@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
    if writeDirectlyToKafka:

        alt = True
        # the topc contains the word 'prod' (as in cqm.prod or cqm.prod.streaming) direct to prod rest proxy endpoint
        if 'dev' in rawTopic:
            # 'dev' is reserved for admins and deployment testing
            KAFKA_REST_PROXY='https://reg-confluent-rest-test.unx.sas.com'
        else:
            # prod and test are collocated on the prod server.
            KAFKA_REST_PROXY='https://reg-confluent-rest.unx.sas.com'

        # Build the first part of this URL and append the final suffix in the loop below
        url=KAFKA_REST_PROXY+"/topics/"+rawTopic

        t = Template('''{ "records": [ { "value": $payload } ] }''')

        msg = t.substitute({'payload': msg})

        if verbose:
            print("PROXY",KAFKA_REST_PROXY)
            print ("URL",url)
            #print ("MSG",msg)

    else:
        # use Mark's web front end which does not require the special adaptions of the payload format, but does login
        topic="?topic="+rawTopic

        logId="&logid=*"
        url = "http://cqmweb.na.sas.com/SendToBroker"+topic+logId
    #@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@


    try:
        x = requests.post(url, headers=hdrs, data=msg)

        # if not 200 print [up to 10K] of message text and response data
        if str(x).find("[200]") == -1:

            if len(msg) <= 10000:
                print("POST MSG\n",msg,"RESPONSE",x)
            else:
                print("POST MSG\n",msg[1:10000],"... trimmed to 10K\nRESPONSE",x)

            if verbose:
                print("POST MSG RESPONSE ",x,"\n")

            print(x.text)
        else:
            if verbose:
                print("POST MSG RESPONSE ",x,"\n")

            if not alt:
                print(x.text)
            else:
                print("OK "+rawTopic)

    except TypeError as err:
        print("TypeError error:", err, " SysInfo=", sys.exc_info())
    except:
        print("Unexpected error:", sys.exc_info())

############################################################################
#
############################################################################
#def initializeLogger():
#    try:
#        # this code path does not work - always throws exception
#        # need to research how to setup pythonlog.conf file.
#        logging.config.fileConfig('pythonlog.conf')
#        logger = logging.getLogger(__name__)
#        eprint ("Path OK")
#    except:
#        logger = logging.getLogger(__name__)
#        eprint ("Error Path - error configuring logger")
#
#    sh = logging.StreamHandler()
#    formatter = logging.Formatter('%(asctime)s: %(name)s: %(levelname)s: %(message)s')
#    sh.setFormatter(formatter)
#    logger.addHandler(sh)
#    # default log level is INFO
#    logger.setLevel(logging.INFO)
#    return logger

############################################################################
#
############################################################################
def eprint(*args, **kwargs) -> None:
    print(*args, file=sys.stderr, **kwargs)

############################################################################
# this data is held in a map within errorStats and indexed by errorId
############################################################################
class CQMPattern:

    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self, src, rep, ign):

        self.source  = src
        self.replace = rep
        self.ignore  = ign
        self.flags   = "s"

        #print("ESC: ",re.escape(self.source))
        if self.ignore:
            #self.regex = re.compile(re.escape(self.source), re.IGNORECASE)
            self.regex = re.compile(self.source, re.IGNORECASE)
        else:
            #self.regex = re.compile(re.escape(self.source))
            self.regex = re.compile(self.source)

    ############################################################################
    #
    ############################################################################
    def apply(self, line) -> str:
        after = self.regex.sub(self.replace,line)
        return after

############################################################################
# this data is held in a map within errorStats and indexed by errorId
############################################################################
class TestGroup:
    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self, ePath, itNum, segVal):

        self.escapedTestLevelPath = ePath
        self.iterationNo = itNum
        self.segmentVal = segVal

    ############################################################################
    #
    ############################################################################
    def __eq__(self, other) -> bool:

        if other is None:
            return False

        if self.escapedTestLevelPath != other.escapedTestLevelPath:
            return False

        if self.iterationNo is None:
            if other.iterationNo is not None:
                return False
        elif self.iterationNo != other.iterationNo:
            return False

        if self.segmentVal is None:
            if other.segmentVal is not None:
                return False
        elif self.segmentVal != other.segmentVal:
            return False

        return True

    ############################################################################
    #
    ############################################################################
    def __ne__(self, other) -> bool:
        return not self.__eq__(other)

    ############################################################################
    #
    ############################################################################
    def __hash__(self):
        prime = 31
        results = 1
        results += prime * results +  self.escapedTestLevelPath.__hash__()
        results += prime * results +  (0 if self.iterationNo is None else self.iterationNo.__hash__())
        results += prime * results +  (0 if self.segmentVal  is None else self.segmentVal.__hash__())
        return results

    ############################################################################
    #
    ############################################################################
    def __str__(self) -> str:
        return "TestGroup ["+self.iterationNo+","+self.segmentVal+","+self.escapedTestLevelPath+"]"
    
############################################################################
# this data is held in a map within errorStats and indexed by errorId
############################################################################
class ErrorAndCount:

    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self, msg):

        self.message = msg
        self.count = 0

    ############################################################################
    #
    ############################################################################
    def increment(self) -> None:
        self.count = self.count + 1

    ############################################################################
    #
    ############################################################################
    def __str__(self) -> str:
        return "Count: "+str(self.count)+" msg: "+self.message

############################################################################
# This structure is held in a keyed indexed by testLevelPath 
# where for non-streaming the constant GLOBAL_TESTLEVEL_PATH is used.
#
# The streaming case keys both errorMap and errorId association to the
# testLevelPath but the non-streaming case, the errorMap is tracked globally
# but the errorId association is tracker per testLevelPath.
############################################################################
class ErrorStats:
        
    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self, root):

        self.rootTestLevelPath = root   # only used in the toString as a debug aid
        self.nextErrorId = 0            # nextErrorId to handout
        self.errorMap = {}              # map<mesg,errorId>
        self.id2ErrorMap = {}           # map<errorId,<mesg & count>>

    ############################################################################
    ############################################################################
    def __str__(self) -> str:
        global globalActiveCQMHelper
        return "----------\n" \
            + "ErrorStats '"+self.rootTestLevelPath+"' \n" \
            + "----------\n" \
            + self.dumpMap("errorMap",self.errorMap) \
            + self.dumpMap("id2ErrorMap",self.id2ErrorMap) \
            + "nextErrorId: "+str(self.nextErrorId)+"\n" \
            + self.dumpMap("errorIdMapList",globalActiveCQMHelper.errorMapIdList) \
                    if globalActiveCQMHelper is not None else ""

    ############################################################################
    ############################################################################
    def dumpMap(self, label:str, myMap) -> str:
        text = "" + label +"\n"
        for key in sorted(myMap.keys()):
            value = myMap[key]
            text += "\t"+key+" = " + value
        return text

    ############################################################################
    # Returns the errorMessage associated with the given errorId
    ############################################################################
    def getMessage(self,errorId) -> Optional[str]:
        ec = None
        if errorId in self.id2ErrorMap:
            ec = self.id2ErrorMap[errorId]

        if ec is not None:
            return ec.message
        return None
        
    ############################################################################
    # When streaming the clear() method is called every time the start() method is 
    # encountered for a testLevelPath. This wipes out the testLevelPath specific
    # errorMap, dataMap, errorIdMap and resets the nextErrorId assignment value
    # to zero. The non-streaming case does not call this. 
    ############################################################################
    def clear(self) -> None:
        self.errorMap = {}
        self.id2ErrorMap = {}
        self.nextErrorId = 0

    ############################################################################
    # The addError method accepts a message and optionally normalizes it locally
    # otherwise the broker handles the normalization (or additional normalization)
    # This method creates a map from message to id for message to id association
    # lookups and maintain a reverser map lookup from errorId back to message.
    # This is the method that maintain the count (or number of times this error
    # was encountered in this JSon segment).
    # 
    # NOTE: the normalize argument comes from the global variable normalize in the helper
    ############################################################################
    # With index and count args it is used to preserve errorId assignment
    ############################################################################
    # ErrorStats.addError
    ############################################################################
    def addError(self, message, index = None, count = None) -> int:

            # VERY IMPORTANT - this is the only call to errorMap.get() in the code AND
            # the normalization is DONE PRIOR to this call by the caller, and thus
            # prior to the lookup (if enabled).
            errorId = None
            if message in self.errorMap:
                errorId = self.errorMap[message]

            ec:ErrorAndCount        # ErrorAndCount initialized on both branch paths
            if errorId is None:
                errorId = self.nextErrorId
                self.nextErrorId = self.nextErrorId+1

                if index is not None:
                    errorId = index
                    # if custom errorId's are passed in and continue to be used
                    # then the nextErrorId needs to be set 1 higher than the highest
                    # current value or value passed in plus 1
                    self.nextErrorId = max(self.nextErrorId, errorId+1)

                self.errorMap[message] = errorId

                ec = ErrorAndCount(message)
                self.id2ErrorMap[errorId] = ec
            else:
                ec = self.id2ErrorMap[errorId]


            # increment the count
            if count is None:
                ec.increment()
            else:
                ec.count = count

            return errorId

    ############################################################################
    # converts the current errorMap structure to the format needed by the JSON
    # payload. This may be either the Global instance for non-streaming or the
    # testLevelPath specific version for the streaming API
    ############################################################################
    # ErrorStats.errorRunListToString
    ############################################################################
    def errorRunListToString(self) -> Optional[str]:
        global normalize

        idMap = {}

        if len(self.errorMap) > 0:
            for errorMsg in self.errorMap:
                errorId = self.errorMap[errorMsg]
                idMap[errorId] = errorMsg

            text = " [\n"
            first = True
            for errorId in sorted(idMap.keys()):
                errorMsg = idMap[errorId]
                ec = self.id2ErrorMap[errorId]   #ErrorAndCount 

                errorMsg = CQMHelper.escapeForJSon(errorMsg)

                if not first:
                    text += ",\n"

                text += "\t{"
                first = False
                text += "\"error_id\": \""+ str(errorId) +"\","
                text += "\"error_cnt\": "+ str(ec.count) +","
                text += "\"error_msg_txt\": \""+ str(errorMsg) +"\","
                text += "\"error_msg_normalization_flg\": "+ str(normalize).lower() +""
                text += " }"

            text += "\n]"
            return text
        else:
            return None

    ############################################################################
    # This returns the error message from the given errorId. This is only used 
    # in debugging. The list of exceptions is returned in consistent alphabetical
    # order for unit test comparisons for equality.
    # input arg errorIdList is TreeSet<Integer> => Represented as HashMap<Integer,Integer> where key=value
    ############################################################################
    @classmethod
    def errorIdToMessage(cls,escapedTestLevelPath, errorIdList) -> str:
        global globalActiveCQMHelper

        exList = {}    # TreeMap<Integer,String> ordered by errorId 
        if errorIdList is not None:
            erStats = None
            if escapedTestLevelPath in globalActiveCQMHelper.errorStatsMap:
                erStats = globalActiveCQMHelper.errorStatsMap[escapedTestLevelPath]   # ErrorStats
            if erStats is not None:
                for index in sorted(errorIdList.keys()):
                    msg = None
                    if index in erStats:
                        msg = erStats.getMessage(index)     # String 
                    if msg is not None:
                        parts = msg.split("\\n")
                        exList[index] = parts[0]
                    else:
                        exList[index] = "--<"+str(escapedTestLevelPath)+"> -> index<"+str(index)+"> msg NOT FOUND"
            else:
                exList[-1]="--<"+str(escapedTestLevelPath)+"> erStats NOT FOUND"

        strbuf = ""

        first = True
        for index in sorted(exList.keys()):
            part = exList[index]
            if not first:
                strbuf += " | "
            first = False
            strbuf += part

        return strbuf
    

############################################################################
#
############################################################################
class CQMHelper:
    ############################################################################
    # class variables
    ############################################################################
    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self):

        # broker choices
        #self.devBrokerList = "regmsgtest04.unx.sas.com:9092,regmsgtest05.unx.sas.com:9092,regmsgtest06.unx.sas.com:9092"
        #self.testProdBrokerList = "regmsgtest04.unx.sas.com:9092,regmsgtest05.unx.sas.com:9092,regmsgtest06.unx.sas.com:9092"
        #self.broker = self.devBrokerList

        # topic must use correct brokerList above - cqm.dev is reserved for admins now
        #self.topic = "cqm.prod"
        self.topic:str = "cqm.test"

        self.email:Optional[str] = None
        self.user:Optional[str] = None
        self.department:Optional[str] = None
        self.testName:Optional[str] = None
        self.testRunName:Optional[str] = None
        self.typeCode:Optional[str] = None
        self.description:Optional[str] = None
        self.configDir:Optional[str] = None
        self.testStartTime = None
        self.testEndTime = None

        self.productName:Optional[str] = None
        self.productVersionNumber = None
        self.productTypeCode:Optional[str] = None

        self.resultUrl:Optional[str] = None
        self.resultCode:Optional[str] = None
        self.containerName:Optional[str] = None
        self.containerId = None
        self.platformCode:Optional[str] = None
        self.packageCode:Optional[str] = None
        self.promotionStage:Optional[str] = None
        self.notification:Optional[str] = None
        self.secure:Optional[bool] = None

        self.retentionTime = '2y'   # default retentionTime will be 2y unless otherwise specified

        self.infrastructureList = None
        self.envVarList = []        # disable capturing all env by default
        self.projectList = None
        self.releaseEventList = None
        self.customAttributeList = None
        self.protocolOptionList = None
        self.priorityCode = None
        self.segmentTypeCode = None # legal values are UNKNOWN and VUSERID
        self.segmentValue = None    # should be numeric

        # initialize maps to empty instead of None
        self.startMap = { }
        self.endMap = { }
        self.priorityMap = { }
        self.classMap = { }
        self.iterationMap = { }
        self.errorStatsMap = { }
        self.errorMapIdList = { }           # this should act like a Map<TestGroup,TreeSet<Integer>>

        self.metricCustomAttributeListMap = { }

        self.publishSequenceNumber:int = 0

        self.PENDING_WRITE:str = ""
        self.PENDING_ERROR_ID_MAP = { }     # This should act like a TreeMap and be iterated in sorted order
        self.PENDING_ERROR_SIZE:int = 0

        self.jsonPayload:str = ""

        self.stack = [ ]

        self.initialized:bool = False
        self.streaming:bool = False
        self.oversized:bool = False
        self.isFirst:bool = True                  # starts defaulted to True

        self.trace:bool = False
        self.verbose:bool = False
        self.verify:bool = False
        self.addSequence:bool = False
        self.SHOW_ERROR_MAPPING:bool = False

        # support for allowing related record_metric calls to batch the calls
        self.oneShotAppend:bool = False

#    ############################################################################
#    # TEST CODE
#    ############################################################################
#    def testLoggerMessages(self):
#        self.logger.critical("msg %s %s","arg1","arg2")
#        self.logger.critical(' [' + __name__ + '] logger           = ' + str(self.logger))
#        self.logger.critical(
#            ' [' + __name__ + '] logger.level     = ' + logging.getLevelName(self.logger.getEffectiveLevel()))
#        self.logger.critical(' [' + __name__ + '] logger.propagate = ' + str(self.logger.propagate))
#        self.logger.critical(' [' + __name__ + '] critical')
#        self.logger.error('    [' + __name__ + '] error')
#        self.logger.warning('  [' + __name__ + '] warning')
#        self.logger.info('     [' + __name__ + '] info')
#        self.logger.debug('    [' + __name__ + '] debug')

    ############################################################################
    ############################################################################
    def __str__(self) -> str:

        attrs = vars(self)

        return "\n----------\n" \
               + "CQMHelper '\n" \
               + "----------\n\t" \
               + "\t".join("%s: %s\n" % item for item in attrs.items())

    ############################################################################
    # 
    ############################################################################
    def initialize(self, env = []) -> None:
        global REGEX_NORMALIZATION_PATTERN_DIR
        global REGEX_NORMALIZATION_PATTERN_FILE
        global globalActiveCQMHelper
        global regExPatterns

        self.validate()

        # find normalization file and load regexs
        name = REGEX_NORMALIZATION_PATTERN_FILE
        files = []
        if REGEX_NORMALIZATION_PATTERN_DIR is not None and os.path.exists(REGEX_NORMALIZATION_PATTERN_DIR):
            files.append( REGEX_NORMALIZATION_PATTERN_DIR +"/"+name )
            files.append( REGEX_NORMALIZATION_PATTERN_DIR +"/conf/"+name )

        if self.configDir is not None:
            files.append( self.configDir+"/"+name )
            files.append( self.configDir+"/conf/"+name )

        files.append( name )
        files.append( "conf/"+name )

        found = False
        for f in files:
            if os.path.exists(f):
                found = True
                self.readRegExFile(f,regExPatterns)
                break

        if not found:
            print("RegEx ",name," does not exist. Current directory is ",os.getcwd(),"")

        # set the global CQMHelper reference to this object
        globalActiveCQMHelper = self

        if env is None:
            env = os.environ # get System env
            self.envVarList = []
            for key, value in env.items():
                if not key.startswith("sas"):
                    value = CQMHelper.escapeForJSon(value)
                    self.envVarList.append([key, value])
        else:
            # prefiltered by caller, but escaped here
            for keyValuePair in env:
                key = keyValuePair[0]
                value = keyValuePair[1]
                value = CQMHelper.escapeForJSon(value)
                self.envVarList.append([key, value])

            self.envVarList = env

        self.initialized = True

    ############################################################################
    #
    ############################################################################
    def isInitialized(self) -> bool:
        # could create another variable to capture this concept but this serves
        return self.initialized

    ############################################################################
    #
    ############################################################################
    def setOneShotAppend(self) -> None:
        self.oneShotAppend = True

    ############################################################################
    #
    ############################################################################
    @classmethod
    def setAugmentHelper(cls,suffix:str) -> None:
        global PYTHON_HELPER 
        PYTHON_HELPER = "python-"+suffix

    ############################################################################
    #
    ############################################################################
    @classmethod
    def setShow(cls) -> None:
        global globalShow
        globalShow = True

    ############################################################################
    #
    ############################################################################
    @classmethod
    def setRegExNormalizationDir(cls,dirName:str) -> None:
        global REGEX_NORMALIZATION_PATTERN_DIR
        REGEX_NORMALIZATION_PATTERN_DIR    = dirName

    ############################################################################
    # This method is a wrapper around the KafkaHelper which actually transmits
    # the JSON payload
    ############################################################################
    def publish(self) -> None:
        global globalShow

        msg = self.jsonPayload

        if globalShow:
            print("JSON\n",msg)
        
        try:
            KafkaHelper_write(msg, self.verbose, self.streaming or self.oversized, self.verify)
        except:
            print("An exception occurred while attempting to publish", sys.exc_info()[0])
        finally:
            self.publishSequenceNumber = self.publishSequenceNumber + 1
            # clear jsonPayload for next message
            self.jsonPayload = ""
            
            # empty the pending errorId list each time JSON is written
            self.PENDING_ERROR_ID_MAP = {}
            self.PENDING_ERROR_SIZE = 0
    
    ############################################################################
    # close is called with no-args only on application exit by the ShutdownHook or by the 
    # application main (or thread block) when it is done with the CQMHelper object
    # This unregisters the CQMHelper from the ShutdownHook.
    ############################################################################
    # When close is called directly and not by the shutdown hooks. The isLast argument
    # is always passed in as False. This is called (primarily by non-streaming case) 
    # to process any pending when the payload has reached the size limit and to 
    # transmit that portion and reset for the next  payload internal method called 
    # when pending json stream must be closed and a new JSON fragment generated
    ############################################################################
    def close(self, isLast=True, printjson=False) -> None:

        global GLOBAL_TESTLEVEL_PATH

        try:
            # record test end time stamp
            # close & flush file 
            message = ""

            # if endTime not set by user - use current time
            useTestEndTime = self.testEndTime
            if isLast and ( useTestEndTime is None or len(useTestEndTime.strip()) == 0):
                useTestEndTime = CQMHelper.getCurrentFormattedTimestamp()
            
            # send final message with test end time
            if self.streaming:
                metaData = self.buildMetaData(self.isFirst)

                protocolOptionListStr = self.protocolOptionListToString("\t",self.protocolOptionList)

                message = "{" \
                        + metaData +"\n"    \
                        +"\"test_run_end_dttm\": \""+useTestEndTime+"\",\n" \
                        + self.notEmptyObject("", "protocol_option_list", protocolOptionListStr)   \
                        +"\"test_result_list\": [\n"    \
                        +"]\n"    \
                        +"}\n"    # end JSON
            else:
                # if nothing has been initialized don't send a garbled payload
                # it needs enough detail to be valid
                if self.jsonPayload is not None and len(self.jsonPayload) == 0:
                    return

                if len(self.PENDING_WRITE) != 0:
                    message += self.PENDING_WRITE
                    self.PENDING_WRITE = ""

                # Add end of JSON string
                errorRunListStr = self.errorRunListToString(GLOBAL_TESTLEVEL_PATH, isLast)
                
                # do not repeat this field if already defined in the payload
                endTime = ""
                if "test_run_end_dttm" not in self.jsonPayload:
                    endTime = self.notEmptyScalar("", "test_run_end_dttm", useTestEndTime,False)

                comma = endTime is not None and len(endTime.strip()) != 0

                if isLast:
                    message += "\n]"+("," if (comma or self.notEmptyArray("", "error_run_list", errorRunListStr,comma)) else " " )+"\n"        \
                            + self.notEmptyArray("", "error_run_list", errorRunListStr,comma)    \
                            + endTime   \
                            +"}\n"      # end JSON
                else:
                    append=""
                    if errorRunListStr is not None and len(errorRunListStr) != 0:
                        append=","

                    message += "\n]"+append+"\n" \
                               + self.notEmptyArray("", "error_run_list", errorRunListStr,False) \
                               +"}\n"      # end JSON


                # flush file and close

            self.jsonPayload += message + "\n"

            if printjson is True: print("\nJSON\n",self.jsonPayload,"\n")

            try:
                # route payloads over 100K to streaming topic
                self.oversized = True if self.jsonPayload is not None and len(self.jsonPayload) > 100000 else False
                self.publish()
            finally:
                self.oversized = False
            
            # reset buffer - in case this was a split call
            self.jsonPayload = ""
            
        finally:
            self.isFirst = True

        global globalActiveCQMHelper

        # if last unregister the helper
        if isLast:
            globalActiveCQMHelper = None

    ############################################################################
    # 
    ############################################################################
    def validate(self) -> None:
        if self.email is None:
            raise RuntimeError("Email is None or zero length and must be defined") 

        if self.testName is None:
            raise RuntimeError("testName is None or zero length and must be defined") 

        if self.testRunName is None:
            raise RuntimeError("testRunName is None or zero length and must be defined") 

        if self.department is None:
            raise RuntimeError("department is None or zero length and must be defined") 


    ############################################################################
    # required
    ############################################################################
    def setStreaming(self, value) -> None:
        self.streaming = value

    ############################################################################
    # optional
    ############################################################################
    # The retentionTime value must be a number followed by one unit character (dwmy)
    # where the unit character is one of 'dwmy' (day, week, month, year)
    # the default is 2y (two years). If this function does not set the retentionTime
    # value, it will remain at the default of '2y'.
    ############################################################################
    def setRetentionTime(self, retention:str) -> None:

        rlen:int = -1
        if retention is not None:
            retention = retention.strip()
            rlen = len(retention)

        if retention is None or rlen == 0:
            raise RuntimeError("Bad retention specification value '"+str(retention)+"' cannot be empty string or null\n"
                +"setRetentionTime() requires a string argument made up "
                +"of a positive integer number (no space) followed by a single unit character,\n"
                +" one of [dwmy], each representing day, week, month or year, using default [2y]")

        # ensure all time units are lower case
        retention = retention.lower()

        timeUnit = retention[rlen-1]
        # if a valid timeunit
        if timeUnit == 'd' or timeUnit == 'w' or timeUnit == 'm' or timeUnit == 'y':

            # extract the number part
            numStr:str = retention[0:(rlen-1)]
            num:int = -1
            try:
                num = int(numStr)
                # if the number part is parseable and positive, accept the argument retention specification
                if num > 0:
                    self.retentionTime = retention
                else:
                    raise RuntimeError("Bad integer value '"+str(num)+"', must be positive\n"
                        +"setRetentionTime() requires a string argument made up "
                        +"of a positive integer number (no space) followed by a single unit character,\n"
                        +" one of [dwmy], each representing day, week, month or year, using default [2y]")
            except:
                raise RuntimeError("Bad integer value '"+str(num)+"', not parseable, non-numeric input value(s)\n"
                    +"setRetentionTime() requires a string argument made up "
                    +"of a positive integer number (no space) followed by a single unit character,\n"
                    +" one of [dwmy], each representing day, week, month or year, using default [2y]")
        else:
            extra:str = ""
            if timeUnit.isdigit():
                extra = ", perhaps timeUnit is missing"
            raise RuntimeError("Bad unit character '"+str(timeUnit)+"', not a supported value, must be one of [dwmy]"+str(extra)+"\n"
                +"setRetentionTime() requires a string argument made up "
                +"of a positive integer number (no space) followed by a single unit character,\n"
                +" one of [dwmy], each representing day, week, month or year, using default [2y]")


    ############################################################################
    def setSegmentTypeCode(self, segId) -> None:
        self.segmentTypeCode = segId

    ############################################################################
    # optional
    ############################################################################
    def setSegmentValue(self, segId) -> None:
        if self.segmentTypeCode is None or len(self.segmentTypeCode) == 0:
            raise RuntimeError("Can't set segmentValue if segmentTypeCode is not already set and not 'UNKNOWN'")

        self.segmentValue = segId

    ############################################################################
    # required
    ############################################################################
    def setEmail(self, value) -> None:
        self.email = value

    ############################################################################
    # required
    ############################################################################
    def setUserId(self, value) -> None:
        self.user = value

    def setUser(self, value) -> None:
        self.user = value

    ############################################################################
    # required
    ############################################################################
    def setDeptName(self, value) -> None:
        self.department = value

    ############################################################################
    # required
    ############################################################################
    def setTestName(self, value) -> None:
        self.testName = value

    ############################################################################
    # required
    ############################################################################
    def setRunName(self, value) -> None:
        self.testRunName = value

    ############################################################################
    # required
    ############################################################################
    def setTestStartTime(self, value) -> None:
        self.testStartTime = value

    ############################################################################
    # optional
    ############################################################################
    def setNormalizeErrors(self,norm) -> None:
        global normalize
        normalize = norm 
    ############################################################################
    # optional
    ############################################################################
    def setTestEndTime(self, value) -> None:
        self.testEndTime = value

    ############################################################################
    # optional
    ############################################################################
    def setTypeCode(self, value) -> None:
        self.typeCode = value

    ############################################################################
    # required
    ############################################################################
    def setDescription(self, value) -> None:
        self.description = value

    ############################################################################
    # assumes current dir or dir/conf if not set (optional)
    ############################################################################
    def setConfigDir(self, value) -> None:
        self.configDir = value

    ############################################################################
    #
    ############################################################################
    def setResultURL(self, value) -> None:
        self.resultUrl = value

    def setResultUrl(self, value) -> None:
        self.resultUrl = value

    ############################################################################
    #
    ############################################################################
    def setResultCode(self, value) -> None:
        self.resultCode = value

    ############################################################################
    #
    ############################################################################
    def setContainerName(self, value) -> None:
        self.containerName = value

    ############################################################################
    #
    ############################################################################
    def setContainerId(self, value) -> None:
        self.containerId = value

    ############################################################################
    # (testedProductName)
    ############################################################################
    def setTestedProductName(self, value) -> None:
        self.productName = value

    ############################################################################
    # (testedProductVersionNumber)
    ############################################################################
    def setTestedProductVersionNumber(self, value) -> None:
        self.productVersionNumber = value

    ############################################################################
    # (testedProductTypeCode)
    ############################################################################
    def setTestedProductTypeCode(self, value) -> None:
        self.productTypeCode = value

    ############################################################################
    # (testedProduct)...
    ############################################################################
    def setTestedProduct(self, name, version, code) -> None:
        self.setTestedProductName(name)
        self.setTestedProductVersionNumber(version)
        self.setTestedProductTypeCode(code)

    ############################################################################
    #
    ############################################################################
    def setProductPlatformCode(self, value) -> None:
        self.platformCode = value

    ############################################################################
    #
    ############################################################################
    def setProductPackageCode(self, value) -> None:
        self.packageCode = value

    ############################################################################
    # The perl version has some standardization of the spelling logic here
    # to match the camel case expected elsewhere
    ############################################################################
    def setPromotionStageCode(self, value) -> None:
        self.promotionStage = self.standardizePromotionStage(value)

    ############################################################################
    # Fix names to match expected camel case
    ############################################################################
    def standardizePromotionStage(self, stage) -> Optional[str]:

        if stage is None:
            return None

        lstage = stage.lower()

        # check against lowercase strings and return mixed case constants
        if lstage == "latest": 
            return "Latest"     

        if lstage == "testready":  
            return "TestReady"  

        if lstage == "verified":   
            return "Verified"   

        if lstage == "prod" or lstage == "production":  
            return "Prod"       

        if lstage == "shipped":    
            return "Shipped"    

        # this will probably fail because we didn't match any expected value
        return stage

    ############################################################################
    #
    ############################################################################
    def setNotification(self, value) -> None:
        self.notification = value

    ############################################################################
    #
    ############################################################################
    def getNotification(self) -> None:
        return self.notification

    ############################################################################
    #
    ############################################################################
    def setSecure(self) -> None:
        self.secure = True

    ############################################################################
    #
    ############################################################################
    def getSecure(self) -> None:
        return self.secure

    ############################################################################

    ############################################################################
    #
    ############################################################################
    def setTopic(self, value:Optional[str]) -> None:
        self.topic = value

    ############################################################################
    #
    ############################################################################
    #def setBroker(self, value):
    #    self.broker = value

    ############################################################################
    #
    ############################################################################
    def setEnvVarList(self, value) -> None:
        if value == "*":
            value = None
        self.envVarList = value

    ############################################################################
    #
    ############################################################################
    def setProjectList(self, value) -> None:
        self.projectList = value

    ############################################################################
    #
    ############################################################################
    def setInfrastructureList(self, value) -> None:
        self.infrastructureList = value

    ############################################################################
    #
    ############################################################################
    def setReleaseEventList(self, value) -> None:
        self.releaseEventList = value


    ############################################################################
    #
    ############################################################################
    def setCustomAttributeList(self, value) -> None:
        self.customAttributeList = value

    ############################################################################
    #
    ############################################################################
    def setProtocolOptionList(self, value) -> None:
        self.protocolOptionList = value

    ############################################################################
    #
    ############################################################################
    def setTrace(self, value) -> None:
        self.trace = value

    ############################################################################
    #
    ############################################################################
    def setVerbose(self, value) -> None:
        self.verbose = value

    ############################################################################
    #
    ############################################################################
    def setVerify(self, value) -> None:
        self.verify = value

    ############################################################################
    # sets the static set of protocol options
    ############################################################################
    def setDefaultProtocolOptions(self,isFullHeader) -> None:
        originHost = CQMHelper.getHostName()
        global PYTHON_HELPER
        global PYTHON_HELPER_VERSION_NUM

        if self.notification is not None and len(self.notification.strip()) != 0:
            if self.secure is not None and self.secure is True:
                self.protocolOptionList = [                       \
                    [ "helper_nm",       PYTHON_HELPER, ],         \
                    [ "origin_host_nm",  originHost, ],            \
                    [ "trace_flg",       str(self.trace).lower(), ],            \
                    [ "streaming_flg",   str(self.streaming).lower(), ],        \
                    [ "full_header_flg", str(isFullHeader).lower(), ],          \
                    [ "helper_version_no", PYTHON_HELPER_VERSION_NUM, ], \
                    [ "notification_txt", self.notification, ], \
                    [ "secure_flg", str(True).lower(), ], \
                    ]
            else:
                self.protocolOptionList = [                       \
                    [ "helper_nm",       PYTHON_HELPER, ],         \
                    [ "origin_host_nm",  originHost, ],            \
                    [ "trace_flg",       str(self.trace).lower(), ],            \
                    [ "streaming_flg",   str(self.streaming).lower(), ],        \
                    [ "full_header_flg", str(isFullHeader).lower(), ],          \
                    [ "helper_version_no", PYTHON_HELPER_VERSION_NUM, ], \
                    [ "notification_txt", self.notification, ], \
                    ]
        else:
            if self.secure is not None and self.secure is True:
                self.protocolOptionList = [ \
                    [ "helper_nm",       PYTHON_HELPER, ], \
                    [ "origin_host_nm",  originHost, ], \
                    [ "trace_flg",       str(self.trace).lower(), ], \
                    [ "streaming_flg",   str(self.streaming).lower(), ], \
                    [ "full_header_flg", str(isFullHeader).lower(), ], \
                    [ "helper_version_no", PYTHON_HELPER_VERSION_NUM, ], \
                    [ "secure_flg", str(True), ], \
                    ]
            else:
                self.protocolOptionList = [ \
                    [ "helper_nm",       PYTHON_HELPER, ], \
                    [ "origin_host_nm",  originHost, ], \
                    [ "trace_flg",       str(self.trace).lower(), ], \
                    [ "streaming_flg",   str(self.streaming).lower(), ], \
                    [ "full_header_flg", str(isFullHeader).lower(), ], \
                    [ "helper_version_no", PYTHON_HELPER_VERSION_NUM, ], \
                    ]

    ############################################################################
    #
    ############################################################################
    def getPriorityCode(self) -> str:
        stackDepth = len(self.stack)
        if stackDepth > 0:
            escapedTestLevelPath = self.getTestLevelPathFromTransactionStack()
            return self.priorityMap[escapedTestLevelPath]
        else:
            # return the global value for recordMetric
            return self.priorityCode

    ############################################################################
    #
    ############################################################################
    def setPriorityCode(self, code:str) -> None:
        stackDepth = len(self.stack)
        if stackDepth > 0:
            escapedTestLevelPath = self.getTestLevelPathFromTransactionStack()
            self.priorityMap[escapedTestLevelPath] = code
        else:
            if code is None or len(code.strip()) == 0 :
                self.priorityCode = None
            else:
                # return the global value for recordMetric
                self.priorityCode = code.strip()

    ############################################################################
    # called by start() method to clear attributes for next call
    # This may also be called by the user in specific parsers or when using
    # the recordMetric call. In this case the value is cleared during the 
    # return from the recordMetric call.
    ############################################################################
    def setMetricCustomAttributeList(self,theList) -> None:
        testLevelPath = self.getTestLevelPathFromTransactionStack()
        if theList is None or len(theList) == 0:
            if testLevelPath in self.metricCustomAttributeListMap:
                del self.metricCustomAttributeListMap[testLevelPath]
        else:
            updated = self.standardizeList(theList)
            self.metricCustomAttributeListMap[testLevelPath] = updated

    ############################################################################
    # CustomAttributes are global and only written in the CQM header (first record)
    # Unlike MetricCustomAttribute which are associated with every metric and are
    # sent out in every Metric JSON block where they are set. These are reset
    # with every start() call.
    ############################################################################
    def setMetricCustomAttribute(self, key, value) -> None:

        testLevelPath = self.getTestLevelPathFromTransactionStack()
        self.metricCustomAttributeListMap[testLevelPath] = [ [ key, value ] ]

    ############################################################################
    # Utility method to get the hostname on windows or *nix hosts
    ############################################################################
    @classmethod
    def getHostName(cls) -> str:
        hostname = socket.gethostname()

        return hostname

    ############################################################################
    ############################################################################
    ############################################################################
    #### GETTERS
    ############################################################################
    ############################################################################
    ############################################################################

    ############################################################################
    #
    ############################################################################
    def getSegmentTypeCode(self) -> Optional[str]:
        return self.segmentTypeCode

    ############################################################################
    #
    ############################################################################
    def getSegmentValue(self) -> Optional[str]:
        return self.segmentValue

    ############################################################################
    #
    ############################################################################
    def getEmail(self) -> Optional[str]:
        return self.email

    ############################################################################
    #
    ############################################################################
    def getUser(self) -> Optional[str]:
        return self.user

    def getUserId(self) -> Optional[str]:
        return self.user


    ############################################################################
    #
    ############################################################################
    def getDeptName(self) -> Optional[str]:
        return self.department

    ############################################################################
    #
    ############################################################################
    def getDepartment(self) -> Optional[str]:
        return self.department

    ############################################################################
    #
    ############################################################################
    def getRetentionTime(self) -> Optional[str]:
        return self.retentionTime

    ############################################################################
    #
    ############################################################################
    def getTestName(self) -> str:
        return self.testName

    ############################################################################
    #
    ############################################################################
    def getTestRunName(self) -> str:
        return self.testRunName

    ############################################################################
    #
    ############################################################################
    def getTestStartTime(self):
        return self.testStartTime

    ############################################################################
    #
    ############################################################################
    def getTestEndTime(self):
        return self.testEndTime

    ############################################################################
    #
    ############################################################################
    def getTypeCode(self) -> Optional[str]:
        return self.typeCode

    ############################################################################
    #
    ############################################################################
    def getDescription(self) -> Optional[str]:
        return self.description

    ############################################################################
    #
    ############################################################################
    def getConfigDir(self) -> Optional[str]:
        return self.configDir

    ############################################################################
    #
    ############################################################################
    def getResultUrl(self) -> Optional[str]:
        return self.resultUrl

    def getResultURL(self) -> Optional[str]:
        return self.resultUrl

    ############################################################################
    #
    ############################################################################
    def getResultCode(self) -> Optional[str]:
        return self.resultCode

    ############################################################################
    #
    ############################################################################
    def getContainerName(self) -> Optional[str]:
        return self.containerName

    ############################################################################
    #
    ############################################################################
    def getContainerId(self):
        return self.containerId

    ############################################################################
    # (testedProductName)
    ############################################################################
    def getTestedProductName(self) -> Optional[str]:
        return self.productName

    ############################################################################
    # (testedProductVersionNumber)
    ############################################################################
    def getTestedProductVersionNumber(self):
        return self.productVersionNumber

    ############################################################################
    # (testedProductTypeCode)
    ############################################################################
    def getTestedProductTypeCode(self) -> Optional[str]:
        return self.productTypeCode

    ############################################################################
    #
    ############################################################################
    def getProductPlatformCode(self) -> Optional[str]:
        return self.platformCode

    ############################################################################
    #
    ############################################################################
    def getProductPackageCode(self) -> Optional[str]:
        return self.packageCode

    ############################################################################
    #
    ############################################################################
    def getPromotionStageCode(self) -> Optional[str]:
        return self.promotionStage


    ############################################################################
    #
    ############################################################################
    def getTopic(self) -> Optional[str]:
        return self.topic

    ############################################################################
    #
    ############################################################################
    #def getBroker(self):
    #    return self.broker

    ############################################################################
    #
    ############################################################################
    def getEnvVarList(self):
        return self.envVarList

    ############################################################################
    #
    ############################################################################
    def getProjectList(self):
        return self.projectList

    ############################################################################
    #
    ############################################################################
    def getInfrastructureList(self):
        return self.infrastructureList

    ############################################################################
    #
    ############################################################################
    def getReleaseEventList(self):
        return self.releaseEventList

    ############################################################################
    #
    ############################################################################
    def getCustomAttributeList(self):
        return self.customAttributeList

    ############################################################################
    #
    ############################################################################
    def getProtocolOptionList(self):
        return self.protocolOptionList

    ############################################################################
    #
    ############################################################################
    def getTrace(self) -> bool:
        return self.trace

    ############################################################################
    #
    ############################################################################
    def getVerbose(self) -> bool:
        return self.verbose

    ############################################################################
    #
    ############################################################################
    def getVerify(self) -> bool:
        return self.verify

    ############################################################################
    ############################################################################
    ############################################################################
    ############################################################################
    #### Execution code begins here
    ############################################################################
    ############################################################################
    ############################################################################
    # Legal formats are:
    # YYYYMMDDHHMMSS[.sss-Z]        LENGTH      TRANSLATION
    # 202010051322                  12          2020-1 -05T13:22
    # 20201005132213                14          2020-1 -05T13:22:13
    # 20201005132213-0400           19
    # 20201005132213.123-0400       23
    #
    # Valid numeric examples        LENGTH
    # 1608050193                    10
    # 1608050193.0                  12
    # 1608050193.000                14
    # 1600976762.9756688            18
    # 1600976761.9756687            18
    ############################################################################
    @classmethod
    def resembledTimestamp(cls,value) -> int:

        if value is None:
            return 0

        #---------------------------------------------------------------------------
        # this block handles all the cases that look like 2021... formatted strings
        # length of 12 does not include seconds
        # length of 14 does
        #---------------------------------------------------------------------------
        if str(value).startswith("20") and len(str(value)) >= 12:
            # eg 2020-09-21T15:33 # 12 digit + 4 separator - missing seconds 2020-09-21T15:31
            if re.match(r'^(2[0-9]{3})-(0[1-9]|1[012])-(0[1-9]|[12][0-9]|3[01])T(0[0-9]|1[0-9]|2[0123]):([012345][0-9])$',str(value),re.M|re.I):
                #print("Value1",value,"\n")
                return 1

            # eg 202009211533 # 12 digit - missing seconds
            if re.match(r'^(2[0-9]{3})(0[1-9]|1[012])(0[1-9]|[12][0-9]|3[01])(0[0-9]|1[0-9]|2[0123])([012345][0-9])$',str(value),re.M|re.I):
                #print("Value1",value,"\n")
                return 1

            # eg 2020-09-21T15:33:22 # 14 & 14+ (+ 5 separators) - down to seconds, with or without fraction and with or without timezone
            if re.match(r'^(2[0-9]{3})-(0[1-9]|1[012])-(0[1-9]|[12][0-9]|3[01])T(0[0-9]|1[0-9]|2[0123]):([012345][0-9]):([012345][0-9])(?:\.\d*)?(?:-\d{4})?$',str(value),re.M|re.I):
                #print("Value2",value,"\n")
                return 1

            # eg 20200921153322 # 14 & 14+ - down to seconds, with or without fraction and with or without timezone
            if re.match(r'^(2[0-9]{3})(0[1-9]|1[012])(0[1-9]|[12][0-9]|3[01])(0[0-9]|1[0-9]|2[0123])([012345][0-9])([012345][0-9])(?:\.\d*)?(?:-\d{4})?$',str(value),re.M|re.I):
                #print("Value2",value,"\n")
                return 1

        #---------------------------------------------------------------------------
        # this block handles all the cases that look like epoch times
        # length of 10 digits or more if char[11] is a '.' digits after . from 0 to 7
        #---------------------------------------------------------------------------
        else:
            # contains ONLY 10 digits
            # OR contains 10 digits followed by . and 0 or more digits
            matchObj =re.match(r'(\d{10})(?:\.\d*)?',str(value),re.M|re.I)

            if matchObj:
                seconds = matchObj.group(1)
                myDate = datetime.utcfromtimestamp(int(seconds))
                # is it a valid epoch time
                #print("VAL ",value," SEC ",seconds," YR ",myDate.year,"\n")
                if str(myDate.year).startswith("202"):
                    return -1

        # this value does not appear to be a valid date string or number of seconds since epoch
        return 0

    ############################################################################
    # Util method
    ############################################################################
    @classmethod
    def getFormattedTimestamp(cls,timestamp:Union[str,float]) -> str:

        if timestamp is None: 
            timestamp = time.time()
        else:
            if CQMHelper.resembledTimestamp(timestamp) == 1:
                return str(timestamp)

            timestamp = float(timestamp)

        unow = datetime.utcfromtimestamp(timestamp)
        tz = unow.astimezone().tzinfo
        dt = datetime.fromtimestamp(timestamp, tz)

        # Format("yyyyMMddHHmmssZ")
        lnow = "%s:%06.3f%s" % ( \
            dt.strftime('%Y-%m-%dT%H:%M'), \
            float("%06.3f" % (dt.second + dt.microsecond / 1e6)), \
            dt.strftime('%z') \
            )

        return lnow

    ############################################################################
    # Util method
    ############################################################################
    @classmethod
    def getCurrentFormattedTimestamp(cls) -> str:

        timestamp:float = time.time()
        now = CQMHelper.getFormattedTimestamp(timestamp)

        return now

    ############################################################################
    # Util method
    # with noArgs it returns an abbreviated timestamp using the current time
    # in the following format
    # with a timestamp arg it uses that value to form the timestamp string
    # @return cqm formatted timestamp for current time, like "2019-02-26_1740"
    ############################################################################
    @classmethod
    def getTestRunUniqueTimestamp(cls,milliSeconds:Union[None,float]=None) -> str:

        if milliSeconds is None:
            milliSeconds = time.time()

        unow = datetime.utcfromtimestamp(milliSeconds)
        tz = unow.astimezone().tzinfo
        dt = datetime.fromtimestamp(milliSeconds, tz)
        lnow = dt.strftime('%Y-%m-%d_%H%M%S')

        return lnow

    ############################################################################
    # internal utility method for building JSON fragment for errorRunList list array
    #
    # it isActive flag is for determining 
    ############################################################################
    def errorRunListToString(self,key, isActive) -> Optional[str]:
        
        # report ALL error messages
        if not isActive:
            if key is None:
                return None
            
            erStats = None
            if key in self.errorStatsMap:
                erStats = self.errorStatsMap[key] # ErrorStats 

            if erStats is None:
                return None

            return erStats.errorRunListToString()

        else:
            # report only active error messages
            erStats = None
            if key in self.errorStatsMap:
                erStats = self.errorStatsMap[key]    # ErrorStats 

            if erStats is None:
                return None

            #print ("ERSTATs",erStats.errorRunListToString())

            # only report actual in use error messages, use the PENDING_ERROR_ID_MAP
            # to find out which errors were in use during this JSON payload and 
            # how many times each was used.
            activeErStats = ErrorStats(GLOBAL_TESTLEVEL_PATH) # ErrorStats 

            for childGroup in self.errorMapIdList:   # childGroup is of type TestGroup

                idList = self.errorMapIdList[childGroup] # TreeSet<Integer> 
                if idList is not None:
                    # @TODO consider adding sorted(idList.keys())
                    for index in idList:
                        if index in self.PENDING_ERROR_ID_MAP:
                            count = self.PENDING_ERROR_ID_MAP[index]
                            msg = erStats.getMessage(index)
                            activeErStats.addError(msg, index, count)

            #return  "\nWAS: " + erStats.errorRunListToString() + "\n" + 
            #        "NOW: " + activeErStats.errorRunListToString()

            return    activeErStats.errorRunListToString()

    ############################################################################
    # adds the new error message to the map and returns the index.
    # limit the message size in the Helper and JSON because it will not take very
    # many exception stacktraces to exceed our JSON payload limit when
    # not streaming. This is public method called by users of CQMHelper.
    # CQMHelper.addError
    ############################################################################
    def addError(self, message) -> int:
        message = CQMHelper.limitMessageLength(message)

        escapedTestLevelPath = self.getTestLevelPathFromTransactionStack()
        iterationNo = self.getIteration(escapedTestLevelPath,False)
        return self.addErrorInternal(TestGroup(escapedTestLevelPath,iterationNo,self.segmentValue),message)

    ############################################################################
    # Limit maximum size of message to prevent memory bloat
    ############################################################################
    @classmethod
    def limitMessageLength(cls,message:str) -> str:
        global MAX_ERROR_MESSAGE_SIZE
        if len(message) <= MAX_ERROR_MESSAGE_SIZE:
            return message
        else:
            return message[0:MAX_ERROR_MESSAGE_SIZE]
    
    ############################################################################
    # internal version of addError used only by recordMetric calls
    ############################################################################
    def addErrorInternal(self,testGroup,message) -> int:
        global normalize

        message = CQMHelper.limitMessageLength(message)

        if normalize:
            message = optionalNormalizeStep(message)

        self.PENDING_ERROR_SIZE += len(message) + 125    # approximately 125 bytes of JSON overhead for error mesg formatting

        # the erStats map for non-streaming case is a single global instance
        # but the errorIdList is per testLevelPath
        key = testGroup.escapedTestLevelPath
        if not self.streaming:
            key = GLOBAL_TESTLEVEL_PATH

        erStats = None
        if key in self.errorStatsMap:
            erStats = self.errorStatsMap[key]    #ErrorStats 

        if erStats is None:
            erStats = ErrorStats(key)
            self.errorStatsMap[key] = erStats
        
        # here the normalize flag comes from the CQMHelper global variable
        errorId = erStats.addError(message)
        
        # reset testLevelPath because errorMapIdList does not use global map
        errorIdList = None
        if testGroup in self.errorMapIdList:
            errorIdList = self.errorMapIdList[testGroup]  # TreeSet<Integer> 

        if errorIdList is None:
            errorIdList = {} # new TreeSet - a TreeSet preserves order
            self.errorMapIdList[testGroup] = errorIdList

        errorIdList[errorId] = errorId # closest thing to a TreeSet is a HashMap on itself
        
        return errorId

#    ############################################################################
#    # Returns the testLevelPath from the array list of nested start calls maintained
#    # by the calls to start/stop (push/pop) onto the stack arraylist.
#    ############################################################################
#    def getTestLevelPathFromTransactionStack(self) -> str:
#        testLevelPath = ""
#        for i in range(len(self.stack)):
#            if i != 0:
#                testLevelPath.append("|")
#
#            part = self.stack[i]
#            testLevelPath.append(part)
#
#        return testLevelPath
# Duplicate of method below
    ############################################################################
    # Returns the testLevelPath from the array list of nested start calls maintained
    # by the calls to start/stop (push/pop) onto the stack arraylist.
    ############################################################################
    def getTestLevelPathFromTransactionStack(self) -> str:
        testLevelPath = ""

        for i in range(len(self.stack)):
            if i != 0:
                testLevelPath = testLevelPath + "|"
            part = self.stack[i]
            testLevelPath = testLevelPath + part

        return testLevelPath

    ############################################################################
    # Util - need to add more validation and testing - right now just returns input
    # This method is used to trim leading and trailing spaces from terms in 
    # the 2D list. It also substitutes None, for any trimmed value whose length
    # becomes zero. If both terms become None, it replaces the nested array of 2
    # elements with a None references which causes it to be deleted.
    ############################################################################
    def standardizeList(self, theList) -> []:

        std = []

        for i in range(len(theList)):
            part = theList[i]
            # if any row in the theList is None or does not
            # contain two items consider it bad (missing)
            if part is None or len(part) != 2:
                pass
            # for rows containing 2 parts
            else:
                # The key is expected to be a String and if not null is stripped of
                # leading and trailing spaces.
                if part[0] is None or len(part[0].strip()) == 0:
                    part[0] = None

                # The value may be a string and if so is stripped of leading and trailing space
                # if not a string is not touched here
                if part[1] is None or (type(part[1]) is str and len(part[1].strip()) == 0):
                    part[1] = None
                
                # if both terms are None or empty - it is the same as whole row missing
                if part[0] is None and part[1] is None:
                    pass
                else:
                    # finally we have valid data
                    if type(part[1]) is str:
                        asStr = "%s" % ( part[1] )
                    else:
                        # don't convert non-string types to a string here
                        asStr = part[1]

                    std.append([ part[0], asStr ])
        
        return std

    ############################################################################
    # Utility function
    ############################################################################
    @classmethod
    def escapeForJSon(cls,aString:str) -> str:
        # escape any characters that are not JSON friendly
        return json.dumps(aString)[1:-1]

    ############################################################################
    # Utility function that replaces every occurrence of a pipe (|) with
    # back slash pipe (\|). This is used to preserve the pipes in references to
    # version numbers and such and not to treat the pipes as array split separators
    ############################################################################
    @classmethod
    def escapePipe(cls,aString:str) -> Optional[str]:

        #print("escapePipe input ("+aString+")")

        if aString is None:
            return None

        # replace all
        aString = aString.replace('|', '\\|', 1000)

        #print("escapePipe output ("+aString+")")

        return aString
    
    ############################################################################
    # Utility function that replaces every occurrence of a backslash pipe (\|) with
    # just pipe (|). This is used to remove escaping characters in the string
    ############################################################################
    @classmethod
    def unescapePipe(cls,aString:str) -> Optional[str]:

        print("unescapePipe input ("+aString+")")
        
        if aString is None:
            return None

        # replace all
        aString = aString.replace('\\|', '|', 1000)

        print("unescapePipe output ("+aString+")")

        return aString

    ############################################################################
    # Given the string array. Return as a testLevelPath pipe separated string
    # excluding the last term. All parts are escaped before adding to the
    # returned string
    # @returns escaped testLevelPath
    ############################################################################
    def getTestLevelParent(self, names) -> str:
        escapedTestLevelPath = ""
        for i in range(len(names)-1):
            if i != 0:
                escapedTestLevelPath = escapedTestLevelPath + "|"
            part = names[i]
            part = CQMHelper.escapePipe(part)
            escapedTestLevelPath = escapedTestLevelPath + part

        return escapedTestLevelPath

    ############################################################################
    # trim standard white space chars except formfeed
    ############################################################################
    @classmethod
    def trimNotFormFeed(cls,inputStr:str)->str:
        inputStr = inputStr.replace(r'^[ \t\r\n]*','')
        inputStr = inputStr.replace(r'[ \t\r\n]*$','')
        return inputStr

    ############################################################################
    # CQM-562a - if path begins/ends with '|' remove that character, as many times as necessary
    # but do not strip escaped pipe symbols
    # strings that begin with |
    # Attempts at regex have been unsuccessful due to the replace except when
    # raw = re.sub(r'\s*\|', '|',raw)
    ############################################################################
    @classmethod
    def stripLeadingPipe(cls,inputStr:str)->str:

        # basically while 'i'th (ie. first) char continues to be '|' increment 'i'
        # advance past all leading |'s
        i:int = 0
        while i < len(inputStr) and (inputStr[i] == '|' or inputStr[i] == ' '):
            i += 1

        #print("stripLeading i=",i)
        # encountered first non '|' char, keep rest of string, i will be at first non '|' char
        inputStr = inputStr[i:]

#System.out.println("Leading  = '"+inputStr+"'")
        return cls.trimNotFormFeed(inputStr)

    ############################################################################
    # CQM-562b - if path begins/ends with '|' remove that character, as many times as necessary
    # but do not strip escaped pipe symbols
    # strings that end with | but not end with \|
    # Attempts at regex have been unsuccessful due to the replace except when
    # raw = re.sub(r'|\s*', '|',raw)
    ############################################################################
    @classmethod
    def stripTrailingPipe(cls,inputStr:str)->str:

        i:int = len(inputStr) - 1
        # basically while 'i'th (ie. last) char continues to be '|' (and preceding char is not '\') decrement 'i'
        while i >= 0 and (inputStr[i] == '|' or inputStr[i] == ' ') and ( i>=1 and inputStr[i-1] != '\\'):
            i -= 1

        #print("stripTrailing i=",i)
        # 'i' will be positioned at the first non-'|' char
        inputStr = inputStr[0:i+1]

#System.out.println("Trailing = '"+inputStr+"'")
        return cls.trimNotFormFeed(inputStr)

    ############################################################################
    # CQM-562 - if path begins/ends with '|' remove that character, as many times as necessary
    ############################################################################
    @classmethod
    def stripLeadingTrailingPipes(cls,inputStr:str)->str:
        return cls.stripLeadingPipe(cls.stripTrailingPipe(inputStr))

    ############################################################################
    # Replace multiple | with single
    # Attempts at regex have been unsuccessful due to the replace except when
    # $was =~ s#\|{2,}#|#g;
    # forward scan only skip when next char is pipe and last is also and not escaped
    ############################################################################
    @classmethod
    def replaceMultiplePipesWithSingle(cls,inputStr:str)->str:

        strbuf = []
        
        n = len(inputStr)
        if n == 0:
            return ""

        prev = ' '
        prevPrev = ' '
        strbuf.append(inputStr[0])
        i:int = 1
        while i < n:
            if inputStr[i] == '|':
                if prev == '|' and prevPrev != '\\':
                    # skip char
                    pass
                else:
                    strbuf.append(inputStr[i])
            else:
                strbuf.append(inputStr[i])
            prevPrev = prev
            prev = inputStr[i]
            i += 1

        # UGLY
        inputStr = "".join([str(item) for item in strbuf])
        inputStr = cls.trimNotFormFeed(inputStr)
#        print("Mutiple  = '"+inputStr+"'")
        return inputStr

    ############################################################################
    # CQM-561 - remove spaces before or after |
    # strip spaces from around pipe
    # but do not strip around escaped pipe symbols
    # Attempts at regex have been unsuccessful due to the replace except when
    #raw = re.sub(r'\|+$', '',raw)
    #raw = re.sub(r'^\|+', '',raw)
    ############################################################################
    @classmethod
    def stripSpacesAroundPipe(cls,inputStr:str)->str:

        # remove leading and trailing spaces so we don't have to deal with that case here
        inputStr = cls.trimNotFormFeed(inputStr)

        if len(inputStr) == 0:
            return ""

        strbuf = inputStr[0]

        prev = 0
        i = 1
        while i < len(inputStr):
            ch = inputStr[i]
            
            # matches any white space char
            if ch == ' ' or ch == '\t' or ch == '\n' or ch == '\r':
                keep:bool = True
                # (space pipe) case
                nextCh:int = i + 1
                if nextCh < len(inputStr):
                    if inputStr[nextCh] == '|':
                        # skip the space
                        keep = False
                
                # (pipe space) case
                if inputStr[prev] == '|':
                    prevPrev:int = prev - 1
                    if prevPrev >= 0:
                        if inputStr[prevPrev] != '\\':
                            # skip the space
                            keep = False

                if keep:
                    strbuf += ch
            else:
                strbuf += ch

            prev = i 
            i += 1
        
#System.out.println("Final    = '"+inputStr+"'")

        return cls.trimNotFormFeed(strbuf)

    ############################################################################
    # Utility function that replaces every occurrence of a pipe  (|) with
    # back slash pipe (\|). This is used to preserve the pipes in references to
    # version numbers and such and not to treat the pipes as array split separators.
    # This method accepts both of these string formats and ensures both convert
    # to the format of the later (2nd one)
    # 
    # "TestName---Summary---Version 1|2"        // using --- to automatically escape pipes
    # "TestName|Summary|Version 1\|2"            // manually escaping pipes
    ###########################################################################
    @classmethod
    def dashEscapeString(cls,raw:str) -> str:
        raw = raw.strip()
        # if raw contains both --- and . then escape the |'s by converting them to _
        # that will preserve the level depth when later splitting by '|' character
        if raw.find("---") != -1 and raw.find("|") != -1:
            raw  = raw.replace("|", "\\|")

        raw  = raw.replace("---", "|")

        # preserve escaped pipe
        raw = re.sub(r'\\\|', '\f',raw)
        #print("ESC-DASH-3: ",raw);

        # CQM-561 - remove spaces before or after |
        raw = cls.stripSpacesAroundPipe(raw)

        #print("ESC-DASH-4: ",raw);

        # CQM-562 - if path begins/ends with '|' remove that character, as many times as necessary
        raw = cls.stripLeadingTrailingPipes(raw)
        raw = cls.replaceMultiplePipesWithSingle(raw)

        #print("ESC-DASH-5: ",raw);

        # restore escaped pipe - after all other substitutions
        raw = re.sub(r'\f', r'\|',raw)
        #print("ESC-DASH-6: ",raw);

        return raw

    ###########################################################################
    # Utility function for splitting testLevelPath that allows pipes (|)s
    # to be both the split character and to be escaped. The alternative split
    # character sequence is --- which is converted to '.'s if found.
    # This returns an array of Strings split on either --- or raw pipe (|)
    # if \| (back slash pipe) is found it will be preserved
    #
    # This first replaces any escaped |'s with FormFeed \f character. Then
    # replaces any --- with | if found. It then attempts to remove any repeating
    # ....'s if found and replace with single pipe. It attempts 10 times.
    # It splits string on literal '|' character. Lastly, it goes thru the
    # resulting pieces and replaces FormFeed with literal '|' character if present
    ###########################################################################
    @classmethod
    def splitTestPath(cls,was:str) -> []:
        
        # CQM-560 - this step was already here
        if was is None or len(was.strip()) == 0:
            return ""

        was = cls.replaceMultiplePipesWithSingle(was)
        
        # CQM-562 - if path begins/ends with '|' remove that character, as many times as necessary
        was = cls.stripLeadingTrailingPipes(was)

#        print("PHASE 0: ",was)

        # if string contains double backslash characters replace with single
        if was.find("\\\\") != -1:
            # this is a regex - replace all
            was = was.replace("\\\\", "\\")
        
        reverseSubstitute = False
        # if string contains slash pipe, then replace all occurrences with FormFeed character
        # then if regular pipes exist it will be safe to split on them
        if was.find("\\|") != -1:
            reverseSubstitute = True
            was = was.replace("\\|", "\f")
        
#        print("PHASE 1: ",was)
        
        # once escaped pipes have been replaced. replace --- with .
        # so later only need to split on .
        if was.find("---") != -1:
            was = was.replace("---","|")

#        print("PHASE 2: ",was)

        # if multiple pipes (.) end up next to each other
        # repeat substituting 1 pipe for 2, attempt up to 10 times
        maxLoop = 10
        while was.find("||") != -1 and --maxLoop > 0:
            was = was.replace("\\|\\|", "|")

        # CQM-561 - (part 1)
        # remove spaces before or after |
        was = cls.stripSpacesAroundPipe(was)

#        print("PHASE 3: ",was)
        ar = []
        if was.find("|") != -1:
#            print("PHASE 3a: "+was)
            ar = was.split("|")
        else:
#            print("PHASE 3b: "+was)
            # no split character, just return original value as a single element array
            ar.append(was) 

#        print("PHASE 4: ", " ".join(ar))

        # if we replaced slash pipe with FormFeed characters above undo the process and 
        # replace them with slash pipe now
        if reverseSubstitute:
            for i in range(len(ar)):
                # When converting to the array format, the escaped pipes can have the escapes removed.
                # This replacement has the side effect un UNEscaping the PIPE which
                # is the intended Array representation.
                if ar[i].find("\f") != -1:
                    ar[i] = ar[i].replace("\f", "\\|")

#        print("PHASE 5: ", " ".join(ar))

        return ar

    ############################################################################
    # "NormalizationPatterns.txt"
    # This file will contain comment lines beginning with '#' character and then
    # single line regex patterns. The idea is to skip all commented lines and 
    # blank lines and return an array of the remaining lines
    #
    # add all compiled regex patterns into argument array
    ############################################################################
    def readRegExFile(self, f, argRegExPatterns) -> None:
        try:
            r = open(f)
            lines = r.readlines()
            r.close()

            line:str
            for line in lines:
                line = line.strip()
                # these lines are keepers
                if len(line) != 0 and not line.startswith("#"):

                    #---------------------------------------------------------------------------
                    # The input line format is s/regex/replace/options
                    # a split on '/' should produce an array with 4 elements
                    #---------------------------------------------------------------------------
                    # part = line.split("/")
                    #---------------------------------------------------------------------------
                    # escaped /'s should not be split on
                    #---------------------------------------------------------------------------
                    # single look behind
                    #split("(?<!\\\\)/")
                    # double look behind and maybe with 10x look behind
                    #split("(?<!(?<![^\\\\]\\\\(?:\\\\{2}){0,10})\\\\)/");
                    part = re.split("(?<!(?<![^\\\\]\\\\(?:\\\\{2}))\\\\)/",line)
                    if len(part) != 4:
                        print("Bad Regex format "+str(len(part))+" terms found input: "+line)
                    else:
                        regex   = part[1]                       # String
                        replace = part[2]                       # String
                        ignore = (part[3].find("i") != -1)      # Boolean

                        # Python doesn't use $1 $2 for backreferences but \1 and \2 instead
                        # so all replace patterns must be altered to replace the $ with \

                        if '$' in replace:
                            save = ''
                            if replace.endswith('$'):
                                save = '$'
                                replace = replace[0:-1]

                            replace = replace.replace('$','\\') + save

                        #print("RegEx pattern (",regex,") replace (",replace,") ignore(",ignore,")")

                        p = CQMPattern(regex,replace,ignore)
                        argRegExPatterns.append(p)
        except:
            traceback.print_stack()
            raise

    ############################################################################
    # part of the start/end mechanism used to keep track of the nested transaction
    # depth used to create the testLevelPath terms. Push is called whenever
    # start is called.
    # @returns escaped testLevelPath
    ############################################################################
    def push(self, testLevel):
        esc = CQMHelper.escapePipe(testLevel)
        # push
        self.stack.append(esc)
        
        escapedTestLevelPath = self.getTestLevelPathFromTransactionStack()
        return escapedTestLevelPath

    ############################################################################
    # part of the start/end mechanism used to keep track of the nested transaction
    # depth used to create the testLevelPath terms. Pop is called whenever
    # end is called.
    # @returns escaped testLevelPath
    ############################################################################
    def pop(self, escapedTestLevel):

        escapedTestLevelPath = self.getTestLevelPathFromTransactionStack()
        
        # ONLY remove if ( blockName is the last entry in the stack array )
        if self.stack[len(self.stack)-1] == escapedTestLevel:
            if escapedTestLevelPath in self.iterationMap:
                del self.iterationMap[escapedTestLevelPath]

            # pop
            self.stack.pop(len(self.stack)-1)

            # return the escapedTestLevelPath as it was before the pop was called
            return escapedTestLevelPath
        else:
            # if the last term does not match the argument testLevel then there
            # is a problem with the callers logic or a bug in the CQM Helper
            raise RuntimeError("Popping "+escapedTestLevel+" does not match value on stack, name was "+self.stack[len(self.stack)-1])

    ############################################################################
    # This ONLY applies to non-streaming case
    #
    # This method checks to see if the JSON under construction has exceeded
    # the maximum allowable size. This is ONLY applicable for the streaming 
    # case. If the buffer has exceeded the maximum size it triggers a flush
    # and reset the counters by calling close.
    #
    # The Kafka default maximum payload is 1MB, this should be limited to less
    # that that to allow the current payload to complete and have room for
    # errors.
    #
    # This method is called in two locations: start and end* methods. From 
    # these two locations it ensures that and end*/append calls are not split
    # up and splits immediately after the current JSON payload under construction
    # is completed.
    ############################################################################
    def checkBufferFull(self):
        if not self.streaming:
            global MAX_PAYLOAD_SIZE
            # the errors need at least 1 metric to accompany them or
            # the code produces a END JSON fragment that is useless
            if (len(self.jsonPayload) > 0) \
                    and ((self.PENDING_ERROR_SIZE + len(self.jsonPayload)) > MAX_PAYLOAD_SIZE):
                print("\n\nExceeded ",MAX_PAYLOAD_SIZE," splitting message")

                # If the endTime is already set and the payload gets too large
                # we temporarily clear the endTime while we call closeJSon()
                # so that the endTime does not end up in the intermediate payload.
                # but we restore it after the closeJSon() call.

                end = self.testEndTime
                self.testEndTime = None

                self.close(False)

                self.testEndTime = end

    ############################################################################
    # This method returns the iteration number for the given testLevelPath and 
    # the flag advance is used to indicate whether as a side effect of this call 
    # it should increment the iteration number for the next call.
    # 
    # This method uses a prefix incrementation, ie the iteration number in the 
    # childMap is initialized to -1. When the first call comes in the value is
    # incremented and 0 is returned. That would happen if an (end/endRecordTime)
    # call were made. If a an 'append' call is made, the advance flag is false
    # and the incrementation does not occur, using the previous value which is the
    # value used by the previous 'end/endRecord/append' call. 
    ############################################################################
    def getIteration(self, escapedTestLevelPath, advance):
        # this split method is needed to account for \. and other
        # special cases found in the string
        path   = CQMHelper.splitTestPath(escapedTestLevelPath)
        parent = self.getTestLevelParent(path)
        child  = path[len(path)-1]
        
        childMap = None
        if parent in self.iterationMap:
            childMap = self.iterationMap[parent]

        if childMap is None:
            childMap = { }
            self.iterationMap[parent] = childMap

        iteration = None
        if child in childMap:
            iteration = childMap[child]

        if iteration is None:
            iteration = -1
            childMap[child] = iteration

        if advance:
            #if child in childMap:
            childMap[child] = childMap[child] + 1

        # give post incrementation value, so that append 
        # picks up using the same iteration value
        iteration = childMap[child]
        
        return iteration

    ############################################################################
    # internal utility method for building JSON fragment for testPath
    # this only escapes backslashes and already expects the input to the escaped for pipes
    ############################################################################
    def buildTestLevels(self,escapedTestLevelPath):
        
        # using simple string form, the broker will have to split the string based up rules about delimiters
        testLevels = "\"test_level_path_txt\":  \""+CQMHelper.escapeForJSon(escapedTestLevelPath)+"\""
        #testLevels = "\"test_level_path_txt\":  \""+escapedTestLevelPath+"\""

        return testLevels

    ############################################################################
    #
    ############################################################################
    def start(self, testLevel, testClass=None):

        self.checkBufferFull()

        escapedTestLevelPath = self.push(testLevel)
        self.validate()
        
        if not self.streaming:
            global GLOBAL_TESTLEVEL_PATH
            key = GLOBAL_TESTLEVEL_PATH
        else:
            key = escapedTestLevelPath

        # clear metricCustomAtributeList
        if escapedTestLevelPath in self.metricCustomAttributeListMap:
            del self.metricCustomAttributeListMap[escapedTestLevelPath]

        #---------------------------------------------------------------------------
        # on start need to clear and reset current key(testLevelPath) but not its
        # children they are taken care of in the end* calls.
        #---------------------------------------------------------------------------
        erStats = None
        if key in self.errorStatsMap:
            erStats = self.errorStatsMap[key]    # ErrorStats 

        if erStats is None:
            erStats = ErrorStats(key)
            self.errorStatsMap[key] = erStats

        iterationNo = self.getIteration(escapedTestLevelPath,False)
        testGroup = TestGroup(escapedTestLevelPath,iterationNo,self.segmentValue)

        # true for both streaming and non-streaming cases
        if testGroup in self.errorMapIdList:
            del self.errorMapIdList[testGroup]

#print("CLEAR(start): "+escapedTestLevelPath+" erStats key="+key+" streaming = "+self.streaming)
        if self.streaming:
            # when streaming 'nextErrorId' is per TestLevelName and must be reset
            erStats.clear()

        #---------------------------------------------------------------------------
        # must clear the priority setting as we enter a new block, if setPriority is
        # called it is then reset for this active start/end block. It is only cleared
        # upon reentry to this testLevelPath on a subsequent iteration
        #---------------------------------------------------------------------------
        if escapedTestLevelPath in self.priorityMap:
            del self.priorityMap[escapedTestLevelPath]

        self.startMap[escapedTestLevelPath] = time.time()   # UTC seconds with micro sec resolution
        self.classMap[escapedTestLevelPath] = testClass

        # start clears any previously saved end data
        if escapedTestLevelPath in self.endMap:
            del self.endMap[escapedTestLevelPath]

        # clear any custom metrics set against the current stack
        # which happens to exactly match the escapedTestLevelPath here
        self.setMetricCustomAttributeList(None)

        return escapedTestLevelPath

    ############################################################################
    # on any form of end* needs to clear the errorStatsMap and errorMapIdList for
    # any entries deeper than the current entry. Those stacks have popped and
    # by the time we end this current stack level there is no way to reach those
    # prior levels in any meaningful way. There data has already been recorded
    # elsewhere. So this is to remove all those children to prevent a memory
    # leak
    ############################################################################
    def endCleanup(self,escapedTestLevelPath):

        if not self.streaming:
            global GLOBAL_TESTLEVEL_PATH
            key = GLOBAL_TESTLEVEL_PATH
        else:
            key = escapedTestLevelPath

        for child in self.errorStatsMap:
            # must be a child of key but not key itself.
            if child.startswith(key) and child != key:
                erStats = ErrorStats(child)     # ErrorStats 
                self.errorStatsMap[child] = erStats

        # true for streaming and non-streaming cases
        remove = []
        for childGroup in self.errorMapIdList:
            # must be a child of key but not escapedTestLevelPath itself.
            if childGroup.escapedTestLevelPath.startswith(escapedTestLevelPath) and childGroup.escapedTestLevelPath is not escapedTestLevelPath:
                remove.append(childGroup)

        # to avoid concurrent mod exception - this remove is outside the above loop
        for childGroup in remove:
            del self.errorMapIdList[childGroup]

    ############################################################################
    # end: The opposite of start(), this is matching end() call.
    #
    # This signature is for implicitly recording "Elapsed Time" ONLY not some 
    # arbitrary metric
    #
    ############################################################################
    def end(self,testLevel):
        escapedTestLevel = CQMHelper.escapePipe(testLevel)
        escapedTestLevelPath = self.pop(escapedTestLevel)
        end = time.time()   # UTC seconds with micro sec resolution
        self.endMap[escapedTestLevelPath] = end

        start = self.startMap[escapedTestLevelPath]

        if start is None:
            eprint("endRecordTime("+escapedTestLevelPath+") called but no corresponding start call was ever made")
            return

        timeInMilliSeconds = end-start
        timeInSeconds = timeInMilliSeconds # /1e3 python already in seconds # convert milli (1e-3) to seconds (1e0)

        self.checkBufferFull()
        self.endCleanup(escapedTestLevelPath)
        self._append(False,escapedTestLevelPath,"Elapsed Time",timeInSeconds)

    ############################################################################
    # endRecordMetric: The opposite of start(), this is matching end*() call.
    #
    # This signature is for recording metric (name and value) with previous start() method time block
    ############################################################################
    def endRecordMetric(self,testLevel, metricName, metricValue):
        escapedTestLevel = CQMHelper.escapePipe(testLevel)
        escapedTestLevelPath = self.pop(escapedTestLevel)
        end = time.time()   # UTC seconds with micro sec resolution
        self.endMap[escapedTestLevelPath] = end

        self.checkBufferFull()
        self.endCleanup(escapedTestLevelPath)
        self._append(False,escapedTestLevelPath,metricName,metricValue)

    ############################################################################
    # appendRecordMetric: The opposite of start(), this is matching append*() call.
    #
    # This signature is for recording metric (name and value) with the same time block as the previous end*() method call
    ############################################################################
    def appendRecordMetric(self,testLevel, metricName, metricValue):
        # temporarily push this testLevel onto existing stack to construct
        # previous path and record metrics associated with that context
        escape = CQMHelper.escapePipe(testLevel)
        try:
            escapedTestLevelPath = self.push(testLevel)
            # do not try to combine this method and the _append method
            # since the _append method is used by all the methods above
            self._append(True,escapedTestLevelPath,metricName,metricValue)
        finally:
            self.pop(escape)

    ############################################################################
    # internal common method called by end, endRecordTime and append methods
    ############################################################################
    def _append(self,fromAppend,escapedTestLevelPath, metricName, metricValue):
        start = self.startMap[escapedTestLevelPath]
        if start is None:
            msg = "End"
            if fromAppend:
                msg = "Append"
            print("timer",msg,"(",escapedTestLevelPath,") called but no corresponding start call was ever made")
            return
        
        end = self.endMap[escapedTestLevelPath]
        if end is None:
            msg = "End"
            if fromAppend:
                msg = "Append"
            # this will ALWAYS only happen if append is called after start without end call first
            print("timer",msg,"(",escapedTestLevelPath,") called but no corresponding end call was ever made")
            return

        startTime = CQMHelper.getFormattedTimestamp(start)    # start/end are already in milliseconds
        endTime   = CQMHelper.getFormattedTimestamp(end  )

        testClass = self.classMap.get(escapedTestLevelPath)
        iterationNo = self.getIteration(escapedTestLevelPath,not fromAppend)
        priority = None
        if escapedTestLevelPath in self.priorityMap:
            priority = self.priorityMap[escapedTestLevelPath]

        self._recordTestMetric(fromAppend,escapedTestLevelPath, testClass, \
            iterationNo, startTime, endTime, metricName, metricValue, priority)

    ############################################################################
    # Support old style signature using '---' separators in testPath
    # 
    # @param testPath containing levels delimited by pipe or "---" natural pipes are escaped by caller with backslash
    # @param startTimestamp eg "20190226174006-0500", can get current ts from CqmHelper.get*FormattedTimestamp()
    # @param endTimestamp eg "20190226174006-0500", can get current ts from CqmHelper.get*FormattedTimestamp()
    # @param metricName eg "Elapsed Time" or "Description"
    # @param metricvalue
    ############################################################################
    def recordMetric(self,testLevelPath, testClass, iterationNo, startTimestamp, endTimestamp, \
            metricName, metricValue, errors=None):
            
        self._wrapRecordTestMetric(self.oneShotAppend,testLevelPath, testClass, iterationNo, \
            startTimestamp, endTimestamp, metricName, metricValue, errors)
        self.oneShotAppend = False
    
    ############################################################################
    ############################################################################
    def _wrapRecordTestMetric(self,fromAppend,testLevelPath, testClass, iterationNo, 
            startTimestamp, endTimestamp, metricName, metricValue, errors = None):

        escapedTestLevelPath = CQMHelper.dashEscapeString(testLevelPath)

        #---------------------------------------------------------------------------
        # when streaming clear the current error data for the current testLevelPath
        # add the specified error messages and clear it again after processing
        #---------------------------------------------------------------------------
        if self.streaming:
            self.errorStatsMap[escapedTestLevelPath] = ErrorStats(escapedTestLevelPath)

        try:
            # add any errors that occurred while collecting this metric
            if errors is not None:
                for errMsg in errors:
                    self.addErrorInternal(TestGroup(escapedTestLevelPath,iterationNo,self.segmentValue),errMsg)

            self._recordTestMetric(fromAppend,escapedTestLevelPath, testClass, \
                iterationNo, startTimestamp, endTimestamp, metricName, metricValue, self.priorityCode)

        finally:
            # clear any custom metric data 
            if not fromAppend:
                self.setMetricCustomAttributeList(None)
                self.priorityCode = None

            #---------------------------------------------------------------------------
            # when streaming clear the current error data for the current testLevelPath
            # add the specified error messages and clear it again after processing
            #---------------------------------------------------------------------------
            if self.streaming:
                self.errorStatsMap[escapedTestLevelPath] = ErrorStats(escapedTestLevelPath)

            # this is not what needs deleting, this deletes all of the error stats, shows indexes but no values for the indexes are included
            #if escapedTestLevelPath in self.errorMapIdList:
            #    print("DELETE", self.errorMapIdList[escapedTestLevelPath] )
            #    del self.errorMapIdList[escapedTestLevelPath] 

    ############################################################################
    # The lowest level recording API. This is responsible for formatting all 
    # result data and constructing the JSON string.
    ############################################################################
    def _recordTestMetric(self,fromAppend, escapedTestLevelPath, testClass, iterationNo, 
            startTimestamp, endTimestamp, metricName, metricValue, priority):
        
        # CQM-560
        if len(escapedTestLevelPath) == 0:
            print("TestLevelPath length found to be 0, skipping this record\n",file=sys.stderr)
            return

        self.checkBufferFull()
        self.validate()

        message = ""
        
        # the PENDING_WRITE is the JSON list terminator and we want to
        # defer adding it until we are not appending, that way all the 
        # appends are in the same list as the original recorded metric
        if not self.streaming and not fromAppend and len(self.PENDING_WRITE) != 0:
            message += self.PENDING_WRITE
            self.PENDING_WRITE = ""

        fullHeader:bool

        # NEW - add to other helpers
        if self.streaming:
            fullHeader = self.isFirst    # full header is same as isFirst
        else:
            fullHeader = True       # when not streaming, we always send a full header

        # sets static list of protocol options plus the varying value for fullHeader
        self.setDefaultProtocolOptions(fullHeader)

        # append only appends a metric to test_metric_list array in JSON
        if not fromAppend or self.streaming or self.isFirst:
            if self.streaming or self.isFirst:
                # build the test level names
                metaData               = self.buildMetaData(self.isFirst)

                # define variable but it is initialized in both paths
                secondaryData:str

                customAttributeListStr = self.customAttributeListToString("\t",self.customAttributeList)
                protocolOptionListStr = self.protocolOptionListToString("\t",self.protocolOptionList)
                errorRunListStr        = None

                if self.streaming:
                    errorRunListStr = self.errorRunListToString(escapedTestLevelPath, False)

                if self.isFirst:
                    projectListStr          = self.projectListToString(self.projectList)
                    releaseEventListStr     = self.releaseEventListToString(self.releaseEventList)
                    infrastructureListStr   = self.infrastructureListToString(self.infrastructureList)
                    envVarListStr           = self.envVarListToString("\t",self.envVarList)

                    # both error_run_list and custom attributes needed for all messages
                    secondaryData = \
                          self.notEmptyArray("", "project_list", projectListStr) \
                        + self.notEmptyArray("", "release_event_list", releaseEventListStr) \
                        + self.notEmptyArray("", "infrastructure_list", infrastructureListStr) \
                        + self.notEmptyArray("", "env_var_list", envVarListStr) \
                        + self.notEmptyObject("", "custom_test_run_attribute_list", customAttributeListStr) \
                        + self.notEmptyObject("", "protocol_option_list", protocolOptionListStr)
                    
                    # for non-streaming case we write at the end with end time
                    # the isFirst flag above lets the non-streaming case get in here once
                    if self.streaming:
                        secondaryData += self.notEmptyArray("", "error_run_list", errorRunListStr)
                else:
                    # both error_run_list and custom attributes needed for all messages
                    #self.notEmptyObject("", "custom_test_run_attribute_list", customAttributeListStr)

                    secondaryData = \
                        self.notEmptyObject("", "protocol_option_list", protocolOptionListStr)
                        
                    # but error_run_list is included in header of streaming messages and footer of non-streaming messages
                    if self.streaming:
                        secondaryData += self.notEmptyArray("", "error_run_list", errorRunListStr)

                message += "{"                          \
                        + metaData +"\n"                \
                        + secondaryData                 \
                        +"\"test_result_list\": [\n"
                # END of if (self.streaming or self.isFirst)

            testLevels = self.buildTestLevels(escapedTestLevelPath)
            
#if ( escapedTestLevelPath.endsWith("|null") || escapedTestLevelPath.contains("|null|") ) {
#    print("CQMHelper.ESC testLevelPath ends with '|null' or contains '|null|' escPath='",escapedTestLevelPath,"'")
#    print()    // handy breakpoint stopat line
#}
##else {
##            print("TestLevelPath: ",escapedTestLevelPath)
##}
            
            # not applicable for numeric and boolean values, but could apply to string values
            #metricValue = CQMHelper.escapeForJSon(metricValue)

            if not self.streaming and not self.isFirst:
                message += ",\n"
            
            testGroup = TestGroup(escapedTestLevelPath,iterationNo,self.segmentValue)

            errorIdList = None
            if testGroup in self.errorMapIdList:
                errorIdList = self.errorMapIdList[testGroup]  # TreeSet<Integer> 
            
            if errorIdList is not None:
                for errorId in errorIdList:
                    count = None
                    if errorId in self.PENDING_ERROR_ID_MAP:
                        count = self.PENDING_ERROR_ID_MAP[errorId]
                    if count is None:
                        count = 0
                        self.PENDING_ERROR_ID_MAP[errorId] = count

                    self.PENDING_ERROR_ID_MAP[errorId] = self.PENDING_ERROR_ID_MAP[errorId] + 1

            errorIdListStr = None
            if errorIdList is not None:
                ar = []
                for key in sorted(errorIdList.keys()):
                    ar.append(key)
                errorIdListStr = str(ar)

            # When called from recordMetric, the testLevelPath will be empty but the
            # escapedTestLevelPath will be defined.
            testLevelPath = self.getTestLevelPathFromTransactionStack()
            if testLevelPath is None or len(testLevelPath) == 0:
                custom = self.metricCustomAttributeListMap.get(testLevelPath)
            else:
                custom = self.metricCustomAttributeListMap.get(escapedTestLevelPath)

            protocolOptions = None

            if self.addSequence:
                protocolOptions = [ [ "sequence",  self.publishSequenceNumber ], ]

            customMetricAttributeListStr = self.customAttributeListToString("\t\t",custom)
            protocolOptionsStr = self.protocolOptionListToString("\t\t",protocolOptions)

            self.isFirst = False    # change this after building the first header block message

            iterationNoAsString = "%s" % iterationNo

            message +=    "\t{\n"   \
                        + "\t" + testLevels + ",\n" \
                        + self.notEmptyScalar("\t", "test_class_nm", testClass) \
                        + self.notEmptyArray ("\t", "test_metric_error_id_list", errorIdListStr) \
                        + self.notEmptyObject("\t", "custom_test_metric_attribute_list", customMetricAttributeListStr) \
                        + self.notEmptyObject("\t", "test_level_protocol_option_list", protocolOptionsStr) \
                        + self.notEmptyScalar("\t", "test_metric_priority_cd", priority) \
                        + self.notEmptyInteger("\t", "test_metric_segment_val", self.segmentValue) \
                        +"\t\"test_metric_iteration_no\": "+iterationNoAsString+",\n" \
                        +"\t\"test_metric_start_dttm\": \""+str(startTimestamp)+"\",\n" \
                        +"\t\"test_metric_end_dttm\":   \""+str(endTimestamp)+"\",\n" \
                        +"\t\"test_metric_list\": [\n"


            # minimal writes for comparing results of Streaming vs non-streaming versions
            if self.SHOW_ERROR_MAPPING:
                key = escapedTestLevelPath
                if not self.streaming:
                    key = GLOBAL_TESTLEVEL_PATH

                estr = ""
                if errorIdListStr is not None:
                    estr = errorIdListStr

                print( "Seq=%02d it=%02d: %-45s '%-20s' eIdL=%-9s %s" % (   \
                    self.publishSequenceNumber,                             \
                    iterationNo,                                            \
                    escapedTestLevelPath,                                   \
                    metricName,                                             \
                    estr,                                                   \
                    ErrorStats.errorIdToMessage(key,errorIdList)            \
                    )
                ) 
        else:
            message += ",\n"
        
# Looking for duplicate insert records in X2R CQM generated data - testRunTime (timestamp) appears to be reused or record is processed many times
#print("INSERT: tn='",self.testName,"' trn='",self.testRunName,"' lv='",escapedTestLevelPath,"' it=",iterationNo," m=",metricName," v=",metricValue," start=",startTimestamp)
        
        metricValueAsString = "%s" % metricValue
        message     += "\t\t{\t"                                    \
                     + "\"test_metric_nm\":  \""+metricName+"\",\t" \
                     + "\"test_metric_val\": "+  (("\""+metricValueAsString+"\"") if metricValue is not None else "null") +   "\t" \
                     + "}"

        if self.streaming:

            # end individual metric list
            # end metric
            # end 'test_result_list'
            # end JSON
            message += "\n\t]\n"    \
                     + "\t}"        \
                     + "\n]\n"      \
                     + "}\n"
        else:
            # The closing test_metric_list "]}" need to be added after last append and before next action
            # and for the non-streaming case are added to a PENDING write buffer to be added at the right time
        
            self.PENDING_WRITE = "\n\t]\n" \
                               + "\t}"
        
        self.jsonPayload += message

        if self.streaming:
            self.publish()

    ############################################################################
    # Used to optionally include a scalar value into a JSON string being built
    # this wraps the 'value' value in double quotes, with optional trailing comma
    ############################################################################
    def notEmptyScalar(self, indent, name, value, comma=True):
        commaRep = ""
        if comma:
            commaRep = ","

        if value is not None and type(value) == str and len(value.strip()) != 0:
            valueAsString = "%s" % value
            return indent+"\""+name+"\": \""+valueAsString+"\""+commaRep+"\n"
        return ""
    
    ############################################################################
    # Used to optionally include a scalar value into a JSON string being built
    # this wraps the 'value' value in double quotes, with optional trailing comma
    ############################################################################
    def notEmptyInteger(self, indent, name, value, comma=True):
        commaRep = ""
        if comma:
            commaRep = ","

        if value is not None and value != 0:
            valueAsString = "%s" % value
            return indent+"\""+name+"\": \""+valueAsString+"\""+commaRep+"\n"
        return ""
    
    ############################################################################
    # Used to optionally include an Array value into a JSON string being built
    # functionally identical to notEmptyObject but named differently for documentation
    # reasons. The value object is a properly formatted JSON array, with optional
    # trailing comma control
    ############################################################################
    def notEmptyArray(self, indent, name, value, comma=True):
        commaRep = ""
        if comma:
            commaRep = ","

        if value is not None and len(value.strip()) != 0:
            valueAsString = "%s" % value
            return indent+"\""+name+"\": "+valueAsString+commaRep+"\n"
        return ""
    
    ############################################################################
    # Used to optionally include an Object value into a JSON string being built
    # functionally identical to notEmptyArray but named differently for documentation
    # reasons. The value object is a properly formatted JSON object
    ############################################################################
    def notEmptyObject(self, indent, name, value) -> str:
        if value is not None and len(value.strip()) != 0:
            valueAsString = "%s" % value
            return indent+"\""+name+"\": "+valueAsString+",\n"
        return ""

    ############################################################################
    # internal utility method for building JSON fragment for custom attribute list array
    #
    # The custom atttribute list is a list of (name,type) pairs, of which either may be
    # None but not both
    ############################################################################
    def customAttributeListToString(self,indent,theList):
        return self.keyValueListToString(indent,theList)

    ############################################################################
    # internal utility method for building JSON fragment for protocol options list array
    #
    # The protocol options list is a list of (name,type) pairs, of which either may be
    # None but not both
    ############################################################################
    def protocolOptionListToString(self,indent,theList):
        return self.keyValueListToString(indent,theList)
    
    ############################################################################
    # internal utility method for building JSON fragment for infrastructure list array
    #
    # The infrastructure list is a list of (name,type) pairs, of which either may be
    # None but not both
    ############################################################################
    def envVarListToString(self,indent,theList):
        return self.keyValueListToString(indent,theList)

    ############################################################################
    # generic form of building a JSON string from a list of key value pairs
    ############################################################################
    def keyValueListToString(self, indent, theList):
        if theList is None:
            return None

#        print("K2V input List.size =",len(theList))
#        for i in range(len(theList)):
#            print("K2V input List[",i,"] = ",theList[i])

        text = " {\n"
        for i in range(len(theList)):
            if i != 0:
                text += ",\n"

            part = theList[i]
            text += indent + "\""+ part[0] +"\""
            text += ": "

            # I don't think part[1] can be None, but if it is we route it thru
            # the first 'if' case.
            if part[1] is None or type(part[1]) is str:
                asStr = "%s" % ( part[1] )
                text += "\""+ asStr +"\""
            else:
                if type(part[1]) is list or isinstance(part[1],list):
                    text += "[" + CQMHelper.escapeForJSon(part[1]) + "]"
                elif type(part[1]) is dict or isinstance(part[1],dict):
                    text += "{" + CQMHelper.escapeForJSon(part[1]) + "}"
                else:
                    asStr = "%s" % ( part[1] )
                    text += "\""+ asStr +"\""
        
        if len(indent) > 0:
            # chop off 1 char from indentation if using TABs 1 indent level
            indent = indent[1:]

        text += "\n"+indent+"}"
        return text
    
    ############################################################################
    # internal utility method for building JSON fragment for key meta data
    ############################################################################
    def buildMetaData(self, first):

        global VERSION

        #print("VERSION = ",VERSION)
        #print("EMAIL = ",self.email)
        #print("TESTNAME = ",self.testName)
        #print("TESTRUNNAME = ",self.testRunName)
        #print("START = ",self.testStartTime)
        #print("DEPT = ",self.department)

        if self.email is None:
            raise RuntimeError("buildMetaData: email is not allowed to be None")
        if self.testName is None:
            raise RuntimeError("buildMetaData: testName is not allowed to be None")
        if self.testRunName is None:
            raise RuntimeError("buildMetaData: testRunName is not allowed to be None")
        if self.testStartTime is None:
            raise RuntimeError("buildMetaData: testStartTime is not allowed to be None")
        if self.department is None:
            raise RuntimeError("buildMetaData: department is not allowed to be None")

        # required fields for all messages
        metaData = "" \
                +"\n" \
                +"\"test_schema_ver_no\": \""+VERSION+"\",\n" \
                +"\"support_email_id\":   \"" + self.email + "\",\n" \
                +"\"test_nm\": \""+self.testName+"\",\n" \
                +"\"retention_tm\": \""+self.retentionTime+"\",\n" \
                +"\"test_run_nm\": \""+self.testRunName+"\",\n" \
                + self.notEmptyScalar("", "test_segment_type_cd", self.segmentTypeCode) \
                +"\"test_run_start_dttm\": \""+self.testStartTime+"\",\n" \
                + "\"department_nm\": \""+self.department+"\""
        
        # this section is only required in the first block of streaming data
        if first:
            metaData += ",\n" \
                + self.notEmptyScalar("","test_run_end_dttm",self.testEndTime) \
                + self.notEmptyScalar("","test_type_cd",self.typeCode) \
                + self.notEmptyScalar("","test_desc",self.description) \
                + self.notEmptyScalar("","test_result_url_txt",self.resultUrl) \
                + self.notEmptyScalar("","test_result_cd",self.resultCode) \
                + self.notEmptyScalar("","test_container_nm",self.containerName) \
                + self.notEmptyScalar("","test_container_id",self.containerId) \
                + self.notEmptyScalar("","tested_product_nm",self.productName) \
                + self.notEmptyScalar("","tested_product_version_no",str(self.productVersionNumber)) \
                + self.notEmptyScalar("","tested_product_type_cd",self.productTypeCode) \
                + self.notEmptyScalar("","product_platform_cd",self.platformCode) \
                + self.notEmptyScalar("","product_package_cd",self.packageCode) \
                + self.notEmptyScalar("","promotion_stage_cd",self.promotionStage) \
                + self.notEmptyScalar("","user_id",self.user) \
                +"\n"
        else:
            metaData += ",\n"
        return metaData

    ############################################################################
    # internal utility method for building JSON fragment for infrastructure list array
    #
    # The infrastructure list is a list of (name,type) pairs, of which either may be
    # null but not both
    ############################################################################
    def infrastructureListToString(self,theList):

        return self.listToString(theList,"infrastructure_nm","infrastructure_type_cd")

    ############################################################################
    # internal utility method for building JSON fragment for infrastructure list array
    #
    # The infrastructure list is a list of (name,type) pairs, of which either may be
    # null but not both
    ############################################################################
    def projectListToString(self, theList):

        return self.listToString(theList,"project_id","project_type_cd")

    ############################################################################
    # internal utility method for building JSON fragment for infrastructure list array
    #
    # The infrastructure list is a list of (name,type) pairs, of which either may be
    # null but not both
    ############################################################################
    def releaseEventListToString(self, theList):

        return self.listToString(theList,"release_event_id","release_event_type_cd")

    ############################################################################
    # This converts a 2D string array into a key:k value:v JSON formatted array of pairs
    ############################################################################
    def listToString(self, theList, keyName, valueName):
        if theList is None:
            return None

        text = " [\n"
        for i in range(len(theList)):
            if i != 0:
                text += ",\n"

            part = theList[i]
            text += "\t{"
            text += "\""+keyName+"\": "

            if part[0] is None:
                text += "\"\""
            else:
                text += "\""+ part[0]  +"\""

            text += ","
            text += "\""+valueName+"\": "

            if part[1] is None:
                text += "\"\""
            else:
                text += "\""+ part[1] +"\""

            text += "}"
        
        text += "\n]"
        return text

############################################################################
############################################################################
#input = "  \\|\\|| SAS | A | B|C \\| D||| \\|\\|"
#print("Input 0 '"+input+"'")
#input = input.strip()
#print("Input 1 '"+input+"'")
#input = CQMHelper.stripLeadingTrailingPipes(input)
#print("Input 2 '"+input+"'")
#input = CQMHelper.stripSpacesAroundPipe(input)
#print("Input 3 '"+input+"'")
#input = CQMHelper.replaceMultiplePipesWithSingle(input)
#print("Input 4 '"+input+"'")
#
#input = CQMHelper.dashEscapeString(input) 
#print("CQM 1 '"+input+"'")
#ar = CQMHelper.splitTestPath(input) 
#input = "|".join(ar)
#print("CQM 2 '"+input+"'")
#
#exit(1)


