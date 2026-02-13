#!/usr/bin/env python
############################################################################
# This is the python CQM parser for spock output files. Those files are in the XUnit
# format and contain only measurement data. The DU under test data is not
# contained within and must be supplied to this program via a config file.
# All the properties understood by CQM are defined in that file.
# When running this program the user must supply a 'testname' for the 
# execution of the test. For the same testcontainer that name should be the
# same for all runs. Internally the CQM Helper will provide a unique name
# for each test_run of that test.
############################################################################

import sys, argparse, re, os, traceback, glob
import xmltodict
import json

sys.path.insert(1, os.getcwd()+'/../../helpers/python')
from CQMHelper import CQMHelper

CQMHelper.setRegExNormalizationDir(os.getcwd()+"/../../helpers/shared")
CQMHelper.setAugmentHelper("spock")

global verbose
global debug

# grep testsuite *.xml | sed -e 's/ /\n/g'  | sed -e 's/>$//' | grep -v testsuite | awk -F= '{print $1}' | sort -u
#
#our %TEST_SUITE_KEYS = (
#    "errors"    => 0,
#    "failures"  => 1,
#    "hostname"  => 2,
#    "name"      => 3,
#    "skipped"   => 4,
#    "tests"     => 5,
#    "time"      => 6,
#    "timestamp" => 7,
#    "aborted"   => 8,  # NEW as of 6/29/22
#);
#
## grep testcase *.xml | sed -e 's/^.*<testcase //' | sed -e 's/" /"\n/g' | awk -F= '{ print $1 }' | sort -u
#our %TEST_CASE_KEYS = (
#    "classname" => 0,
#    "name"      => 1,
#    "time"      => 2,
#    "priority"  => 3,       # this is via Paul Smiley's Java Annotation mechanism, if present
#);

global nextSuite
nextSuite = 0

############################################################################
#
############################################################################
class SpockCQMParser:

    ############################################################################
    # CTOR - for this class, it requires the testName which is both saves as a 
    # field and stuffs into the properties map as if it read it from the prop file
    ############################################################################
    def __init__(self):

        self.propMap  = {} # properties hashmap

        self.testName = None
        self.propMap["test_nm"] = None
        self.propMap["_runNameExt"] = None
        self.lastTimestamp = None

        self.failureText = ""

        self.cqm = None
        self.args = None
        # for backward compatibility witn Don's sdstestParser.py
        self.debug = False
        self.verbose = False

        self.customAttrDoc = None

    ############################################################################
    #
    ############################################################################
    def setup(self,args):
        #print("CTOR: testName = ",args.test_nm)
        self.args = args
        # for backward compatibility witn Don's sdstestParser.py
        self.debug = args.debug
        self.verbose = args.verbose

        self.testName = args.test_nm
        self.propMap["test_nm"] = args.test_nm
        return self

############################################################################
# Code begins here. These two MAPS are only used for key validation and to
# detect any unexpected keys in the input data.
############################################################################


    ############################################################################
    # The grep command below will extract from the XML input the keyword terms
    # found in the testsuite input line.
    #
    # grep testsuite *.xml | sed -e 's/ /\n/g'  | sed -e 's/>$//' | grep -v testsuite | awk -F= '{print $1}' | sort -u
    #
    # This function performs a similar function, except that it captures not only
    # the keys but the values as well and saves the data into a hashmap that is
    # returned. This function is called for every line of input containing the
    # term '<testsuite'.
    #
    # undef is returned for any line that is mistakenly called
    ############################################################################
    def processTestSuiteXML(self,propMap, testsuite):
        if testsuite is None:
            return None

        # extract testsuite attribute keys and values
        myMap = {}
        for keyName in testsuite.attrib:
            myValue = testsuite.attrib[keyName]
            myMap[keyName] = myValue
            if self.args.debug:
                print ("processTestSuite: key:",keyName,'=',myValue)

        if "name" not in myMap or myMap["name"] is None:
            global nextSuite
            nextSuite+=1
            myMap["name"] = 'testSuite-'+str(nextSuite)

        if "timestamp" not in myMap or myMap["timestamp"] is None:
            if "test_run_timestamp" in propMap:
                myMap["timestamp"] = propMap["test_run_timestamp"]

        if "timestamp" not in myMap or myMap["timestamp"] is None:
            raise RuntimeError("Neither the testsuite record nor the properties file defined the 'timestamp' attribute (or prop 'test_run_timestamp' (default))")

        return myMap

    ############################################################################
    def processTestSuite(self,propMap, line):

        # return undef when encountering the end of testsuite line
        if line.startswith("</testsuite>"):
            return None 

        line = line.strip()

        line = line.replace("<testsuite ","")# remove begin xml block marker
        line = line.replace("</testsuite>","")# remove end xml block marker if multi-line

        # order matters on these two - and they are regex's because of the $ (end of line marker)
        line = re.sub("/>$","",line)   # chop off XML end block '/>'
        line = re.sub(">$","",line)    # remove end xml block marker if single-line '>'

        line = line.replace("'",'"')    # replace (') with (") so later logic can use only "
        line = line.replace('" ','"\n') # replace (" ) with ("\n) so that we can split on newline later

        parts = line.split("\n")

        myMap = {}
        for part in parts:

            # skip blank lines
            if len(part.strip()) == 0:
                continue

            # paranoia test
            # skip line if it does not contain =
            if part.find("=") == -1:
                continue

            if self.args.debug:
                print("\t\tPart:",part)

            temp = part.split("=")
            key = temp[0].strip().strip('\"')
            value = temp[1].strip().strip('\"')

            myMap[key] = value

            if self.args.debug:
                print("\t\t'",key,"'\t\t=>\t\t'",value,"'")

        if "name" not in myMap or myMap["name"] is None:
            global nextSuite
            nextSuite+=1
            myMap["name"] = 'testSuite-'+str(nextSuite)

        if "timestamp" not in myMap or myMap["timestamp"] is None:
            if "test_run_timestamp" in propMap:
                myMap["timestamp"] = propMap["test_run_timestamp"]

        if "timestamp" not in myMap or myMap["timestamp"] is None:
            raise RuntimeError("Neither the testsuite record nor the properties file defined the 'timestamp' attribute (or prop 'test_run_timestamp' (default))")

        return myMap

    ############################################################################
    # The grep command below will extract from the XML input the keyword terms
    # found in the testcase input line.
    #
    # grep testcase *.xml | sed -e 's/^.*<testcase //' | sed -e 's/" /"\n/g' | awk -F= '{ print $1 }' | sort -u
    #
    # This function performs a similar function, except that it captures not only
    # the keys but the values as well and saves the data into a hashmap that is
    # returned. This function is called for every line of input containing the
    # term '<testcase'.
    #
    # undef is returned for any line that is mistakenly called
    ############################################################################
    def processTestCaseXML(self,propMap, testcase):
        if testcase is None:
            return None

        myMap = {}
        for keyName in testcase.attrib:
            myValue = testcase.attrib[keyName]
            myMap[keyName] = myValue
            ############
            # this is both a backward compatibility bug preservation
            # and safe guard against the abuse of the values going into
            # the test_level_path. With this this 300 byte long text
            # would be the last element in the test_level_path and 99% of it
            # is garbage. In many cases a few more words would have been useful
            # but it is not automatable in any useful way.
            ############
            if keyName == 'name' and '=' in myValue:
                pos = myValue.index('=')
                myValue = myValue[0:pos].strip()
                myMap[keyName] = myValue

            ############
            if self.args.debug:
                print ("processTestCase: key:",keyName,'=',myValue)

        return myMap

    ############################################################################
    def processTestCase(self,propMap, line):

        # return undef when encountering the end of testsuite line
        if line.startswith("</testcase>"):
            return None 

        #print("ENTER: processTestCase(",line,")")

        line = line.strip()

        line = line.replace("<testcase ","")# remove begin xml block marker
        line = line.replace("</testcase>","")# remove end xml block marker if multi-line

        # order matters on these two - and they are regex's because of the $ (end of line marker)
        line = re.sub("/>$","",line)   # chop off XML end block '/>'
        line = re.sub(">$","",line)    # remove end xml block marker if single-line '>'

        line = line.replace("'",'"')    # replace (') with (") so later logic can use only "
        line = line.replace('" ','"\n') # replace (" ) with ("\n) so that we can split on newline later

        parts = line.split("\n")

        myMap = {}
        for part in parts:

            part = part.strip()

            # skip blank lines - there is an empty line getting past this test
            if len(part) == 0:
                continue

            # paranoia test
            # skip line if it does not contain =
            if part.find("=") == -1:
                continue

            #print("\t\tPART FIND: ",part.find("="))

            if self.args.debug:
                print("\t\tPART: '",part,"'")

            temp = part.split("=")

            key = temp[0].strip().strip('"')
            value = temp[1].strip().strip('"')

            myMap[key] = value

            if self.args.debug:
                print("\t\t'",key,"'\t\t=>\t\t'",value,"'")
        
        return myMap

    ############################################################################
    # Looks for any testsuite with a specified start time and if multiple
    # matches are found chooses the lowest one
    ############################################################################
    def scanFilesForFirstTimestamp(self,propMap, files):
        suiteMap = None
        caseMap = None
        startTime = None

        #print("Enter Process Files:",files)

        for file in files:
#            if self.args.debug:
#                print("\tFile:",file)

            if not os.path.exists(file):
                print("File ",file," does not exist")
                continue

#            print("OPEN File ",file," ")
            try:
                r = open(file, encoding = 'cp850')
                slurp = r.readlines()
                r.close()

#                if self.args.debug:
#                    print("\tFile content len =",len(slurp))

                for line in slurp:
                    line = line.strip()
                    if len(line) == 0:
                        continue
                    if line.startswith("<testsuites") or line.startswith("<\\testsuites>") :
                        # ignore the plural form
                        pass
                    elif line.startswith("<testsuite"):
                        myMap = self.processTestSuite(propMap,line)
                        if myMap is not None:
                            suiteMap = myMap
                            if "timestamp" in myMap:
                                sTime = myMap["timestamp"]
                                if startTime is None:
                                    startTime = sTime
                                else:
                                    if sTime < startTime:
                                        startTime = sTime
            except:
                traceback.print_stack()
                raise

            if startTime is not None:
                propMap["test_run_start_dttm"] = startTime
        
    
    ############################################################################
    # Here is where you put your logic to extract the portion of the 'Text'
    # message that you want to store in the custom attributes
    ############################################################################
    def extractKeyTextPart(self,text):

        # sanity check protecting the split clause below
        if text is None:
            return text
        #---------------------------------------------------------------------------
        # here is an example, from what you have described, you appear to be interested
        # in the first 5 newline separate terms in the '#text' paramter. Here is 
        # how that can be done. I can't say that this will work for all input files
        # probably needs some sanity checks that the keywords that you want are in
        # the array, etc
        #---------------------------------------------------------------------------
#        ar = text.split('\n')
#        if len(ar) > 5:
#           return "\n".join([ar[i] for i in range(5)])

        #---------------------------------------------------------------------------
        # upon closer inspection, the message section contains identical information
        # to the first 5 elements, perhaps you only wanted the first here
        #---------------------------------------------------------------------------
        ar = text.split('\n')
        if len(ar) > 1:
           return ar[0]

        return text

    ############################################################################
    # Here is where you put your logic to extract the portion of the 'Type'
    # message that you want to store in the custom attributes
    ############################################################################
    def extractKeyTypePart(self,text):
        #---------------------------------------------------------------------------
        # add your extraction logic here
        #---------------------------------------------------------------------------
        return text

    ############################################################################
    # Here is where you put your logic to extract the portion of the 'Message'
    # message that you want to store in the custom attributes
    ############################################################################
    def extractKeyMessagePart(self,text):
        #---------------------------------------------------------------------------
        # add your extraction logic here
        #---------------------------------------------------------------------------
        return text

    ############################################################################
    # XML version of the below extractCustomPartOfFailureText() LOGIC
    ############################################################################
    def extractCustomPartOfFailureXML(self, propMap, caseMap, failure):

        self.customAttrDoc = {}

        # For whatever reason the default capture from these values was only the first line
        # when the value failure value was multiline. That is what extreactKeyTextPart does

        if failure.text is not None and len(failure.text) != 0:
            #print("CUSTOM PART", 'text', "VALUE\n", failure.text)
            self.customAttrDoc['text'] = self.escapeUnicode(self.extractKeyTextPart(failure.text))

        # the original parser only pulls from these attributes to construct the limitCause
        # but to make comparisons possible I needed to enforce the order
        iterationOrder:list = ['text', 'type', 'message']
        for part in iterationOrder:
            if part in failure.attrib:
                value = failure.attrib[part]
                #print("CUSTOM PART",part,"VALUE\n",value)
                #self.customAttrDoc[part] = self.escapeUnicode(self.extractKeyTextPart(value))
                self.customAttrDoc[part] = self.escapeUnicode(value)


    ############################################################################
    # This method is available for the subclass to override to perform any 
    # sort of analysis of the failure text and save it off into structures to
    # record later in the setAnyCustomAttributesAndReturnErrors.
    ############################################################################
    def extractCustomPartOfFailureText(self):

        self.customAttrDoc = {}

        data = "<?xml version='1.0' encoding='utf-8'?>\n"+self.failureText+"\n"

        #dataLen = len(data) # 137,997 when error occurs
        try:
            xpars = xmltodict.parse(data)
        except Exception as err:
            print(
                "Exception: XML Custom Failure text extraction failed due to 'usually' illegal characers in failure text")  # some error in attempting to parse the reconstructed XML
            print("Exception:", err)
            # do nothing wasn't the kind of message that Paul was interested in
            return

        try:
            jsonStr = json.dumps(xpars,indent=2)
            jsonObj = json.loads(jsonStr)

#            print("JSON\n",jsonStr,"\nEND JSON")


            # only update the failure text if the json obj has the right kind of fields
            if '#text' in jsonObj['failure']:
                self.customAttrDoc['text'] = self.escapeUnicode(self.extractKeyTextPart(jsonObj['failure']['#text']))
            else:
                #print("No #text")
                pass

            if '@type' in jsonObj['failure']:
                self.customAttrDoc['type'] = self.escapeUnicode(self.extractKeyTypePart(jsonObj['failure']['@type']))
            else:
                #print("No @type")
                pass

            if '@message' in jsonObj['failure']:
                self.customAttrDoc['message'] = self.escapeUnicode(self.extractKeyMessagePart(jsonObj['failure']['@message']))
            else:
                #print("No @message")
                pass
        except Exception as err:
            print(
                "Exception: JSON Custom Failure text extraction")  # some error in attempting to parse the reconstructed XML
            print("Exception:", err)
            # do nothing wasn't the kind of message that Paul was interested in
            return

    ############################################################################
    # method hooks to give subclasses hooks for action when new item occurs
    ############################################################################
    def newTestSuite(self):
        pass

    ############################################################################
    # method hooks to give subclasses hooks for action when new item occurs
    ############################################################################
    def newTestCase(self):
        self.customAttrDoc = None

        pass

    ############################################################################
    # method hooks to give subclasses hooks for action when new item occurs
    ############################################################################
    def newFailure(self):
        pass

    ############################################################################
    # This is provided for subclasses, Paul's parser explicitly calls this method
    ############################################################################
    def escapeUnicode(self,txt):
        #txt = txt.replace('\\\\u','UNICODE-')
        txt = txt.encode('ascii','ignore').decode()
        return txt

    ############################################################################
    # This method is only called when there a line starts with "<failure"...
    # the reader is passed because this method needs to read until the end
    # tag for the failure is encountered, either <failure msg="x" \> or
    # another line containing </failure>
    # in any event the first line is passed it and based upon its contents
    # this method will decide whether to read more lines
    ############################################################################
    def processFailureXML(self,propMap,caseMap,failure):

        # self.failureText is concatenation of all attrib key=val and body replaced as key=body
        # in order to look like an attribute
        # this is passed to storeFailureData which appends to caseMap['failure'] list of lines
        # for multiline case ONLY: this text is scanned to extract 3 values (type, message, text)
        # into customAttr in the function self.extractCustomPartOfFailureText()

        # in XML version is might be better to store these in a map
        failureAsLine =''
        for part in failure.attrib:
            value = failure.attrib[part]
            value = value.replace("'",'"')
            value = '"' + value + '"'
            #print('Failure: '+part+'='+value)
            failureAsLine += (part+'='+value+'\n')

        if failure.text is not None:
            # Don't parser depends on this being defined as key, but he does not use the XML parser
            #print('Failure: key='+failure.text+'\n')
            failureAsLine += ('key='+failure.text)      ## +'\n'

        self.failureText += failureAsLine

        # for multiline call extraction logic for custom Attributes
        # if 'failure' not in caseMap and len(caseMap['failure']) > 1:
        # I think this was an oversight bug in the original implementation
        # that the single line case did not call this, is causes the missing
        # of the limitCause in many cases
        self.extractCustomPartOfFailureXML(propMap, caseMap, failure)

        # always call this - single or multiline
        self.storeFailureData(caseMap, failureAsLine)
        # end this is the definition of storeFailureData

    ############################################################################
    ############################################################################
    def processFailure(self,propMap,caseMap, line, continuation):

        if not continuation:
            self.failureText = ""

        # bug work around for limitClause population on single line failure message
        origLine = line

        # if either of these conditions are met then the failure block is assumed to continue
        more = not "</failure>" in line and not '/>' in line

        #print("ENTER: processFailure(",continuation,",",more,") line ='"+line+"'")

        # for multi line case do not alter text
        if not continuation and not more:
            line = line.strip()
            line = line.replace("<failure ","")# remove begin xml block marker
            line = line.replace("</failure>","")# remove end xml block marker if multi-line

            # this line is capturing the body of the failure text into a artificial key called 'key'
            line = line.replace(">","\nkey=")# remove end xml block marker for the failure block and replace it with a key=pair def

            # order matters on these two - and they are regex's because of the $ (end of line marker)
            line = re.sub("/>$","",line)   # chop off XML end block '/>'
            line = re.sub(">$","",line)    # remove end xml block marker if single-line '>'

            line = line.replace("'",'"')    # replace (') with (") so later logic can use only "
            line = line.replace('" ','"\n') # replace (" ) with ("\n) so that we can split on newline later

        if continuation or more:
            self.failureText = self.failureText+"\n"+line
            if not more:

                self.extractCustomPartOfFailureText()   # this happens to only be called for multiline case (bug?? or intentional)

                self.storeFailureData(caseMap,self.failureText)
        else:
            # bug work around for limitClause population on single line failure message
            self.failureText = origLine
            self.extractCustomPartOfFailureText()

            self.storeFailureData(caseMap,line) # store striped of any <xml> markers

        return more

    ############################################################################
    # called for every key/value pair found in the failure line record
    # but unless the setAnyCustomAttributesAndReturnErrors is overridden to 
    # put this data in custom attributes or return some part of this text it is not recorded.
    ############################################################################
    def storeFailureData(self,caseMap,line):
        #===========================================================================
        # If this is the first failure encountered in this testCase, create the 
        # map entry and associate it with the testCase
        #===========================================================================
        if 'failure' not in caseMap:
            caseMap['failure'] = []

        #print("Store fail:",line)
        # concatenate all the lines between start and end failure tags
        caseMap['failure'].append(line)
        pass


    ############################################################################
    # This is the main driver function. It is given the CQM properties map and 
    # a list of files to process. It iterates over the list of files, reads each
    # one and processes them line by line, calling processTestSuite or processTestCase
    # accordingly. After each of those calls it then calls recordSuite or recordCase
    # to convert the data in the CQM recordMetric calls. Lastly it publishes
    # JSON structure built by the CQM API calls to the kafka topic for processing. 
    ############################################################################
    def process(self,propMap, files):

        # no need to double process file processing if this value is already set
        if "test_run_start_dttm" not in propMap \
                or len(propMap["test_run_start_dttm"]) == 0:
            if self.args.verbose:
                print("SCAN for first timestamps")
            self.scanFilesForFirstTimestamp(propMap,files)
            global nextSuite
            nextSuite = 0

        # make sure test_run_start_dttm is not 0 or a 1969-1970 date
        if "test_run_start_dttm" not in propMap \
                or len(propMap["test_run_start_dttm"]) == 0 \
                or "1969-" in propMap["test_run_start_dttm"] \
                or "1970-" in propMap["test_run_start_dttm"] \
                or ( "test_run_start_dttm" in propMap and propMap["test_run_start_dttm"] == "0" ):
            print("Illegal value for test_run_start_dttm, may not be None, or Jan 1, 1970 +/-TZ, value",
                  "'"+propMap['test_run_start_dttm']+"'" if 'test_run_start_dttm' in propMap and propMap['test_run_start_dttm'] is not None else "None")
            sys.exit(1)

        if self.args.verbose:
            print("Enter Process Files:",files)

        cqm = self.startRecording(propMap)

        if self.args.xml or self.args.lxml:
            self.processFilesWithXMLParser(cqm,propMap,files)
        else:
            self.processFiles(cqm,propMap,files)

        # the end time is most likely the same as the start time
        if self.lastTimestamp is not None:
            cqm.setTestEndTime(self.lastTimestamp)

        # publish on exit
        cqm.close()

    ############################################################################
    # Old brain-dead parser
    ############################################################################
    def processFiles(self, cqm, propMap, files):
        isMore = False
        processingTestCase = False
        suiteMap = None
        caseMap = None

        for file in files:
            if self.args.debug:
                print("\tFile:", file)

            if not os.path.exists(file):
                print("File ", file, " does not exist")
                continue

            # make this visible in the except blok
            if self.args.verbose:
                print("OPEN File ", file, " ")

            # debugging limiting input to a single sample from Don McGee input dir
            #print ("Allison Filter")
            #if '-TESTS-TestSuites.xml' in file:
            #    continue
            #print ("Paul Filter")
            #if not 'small' in file:
            #    continue

            #print("OPEN File ", file, " ")

            try:
                r = open(file, "r")  # , encoding = 'cp850')
                slurp = r.readlines()
                r.close()

                #if self.args.debug:
                #    print("\tXML File content json len =",len(jsonStr))

                lineNo:int = 0
                for line in slurp:
                    lineNo += 1
                    line = line.strip()
                    if len(line) == 0:
                        continue

                    # the failure call indicated a block of records and not a line, then continue reading until end is reached
                    if isMore:
                        isMore = self.processFailure(propMap,caseMap,line,isMore)
                        continue

                    if line.startswith("<testsuites") or line.startswith("<\\testsuites>") :
                        # ignore the plural form
                        pass
                    elif line.startswith("<testsuite"):
                        self.newTestSuite()
                        myMap = self.processTestSuite(propMap,line)
                        if myMap is not None:
                            suiteMap = myMap
                            self.recordSuite(cqm,propMap,suiteMap)
                    elif line.startswith("<testcase"):
                        #print("CALL: processTestCase($line);")
                        self.newTestCase()
                        caseMap = self.processTestCase(propMap,line)
                        processingTestCase = True

                        if line.endswith('/>'):
                            processingTestCase = False

                            if caseMap is not None:
                                self.recordCase(cqm,propMap,suiteMap,caseMap)

                    # This should pickup where prev left off
                    elif line.startswith("<failure"):
                        self.newFailure()
                        isMore = self.processFailure(propMap,caseMap,line,isMore)

                    # if testcase is over multiple lines
                    elif line.startswith("</testcase>") or (line.strip() == "/>" and processingTestCase):
                        processingTestCase = False

                        if caseMap is not None:
                            self.recordCase(cqm,propMap,suiteMap,caseMap)

                    elif line.startswith("<skipped/>") or line.startswith("<skipped />"):
                        caseMap['skipped'] = str(True)

                    elif line.startswith("<failure") and processingTestCase:
                        caseMap['failed'] = str(True)

                    elif line.startswith("<error") and processingTestCase:
                        caseMap['error'] = str(True)

                    #else:
                    #    print("LINE UNHANDLED",line)
                    #    if lineNo > 100:
                    #        print("Exit...")
                    #        sys.exit(0)

            except:
                traceback.print_stack()
                raise

    ############################################################################
    # This implementation supports and understands the full XML syntax and allows
    # highly variable formating. But it does require perfectly compliant XML input
    # it has been tested with both std xml that comes with python and lxml 3rd
    # party package
    ############################################################################
    def processFilesWithXMLParser(self, cqm, propMap, files):

        if self.args.xml:
            # Standard build-in XML parser
            import xml.etree.ElementTree as ET
        elif self.args.lxml:
            # using a different xml parser - both produce same result
            # in most cases but not for DON and or sample5 and order appears
            # random and may be other errors
            from lxml import etree as ET

        isMore = False
        processingTestCase = False
        suiteMap = None
        caseMap = None

        for file in files:
            if self.args.debug:
                print("\tFile:",file)

            if not os.path.exists(file):
                print("File ",file," does not exist")
                continue

            # make this visible in the except blok
            if self.args.verbose:
                print("OPEN File ",file," ")

            # debugging limiting input to a single sample from Don McGee input dir
            #print ("Paul Filter")
            #if not 'small' in file:
            #    continue
            #print("OPEN File ",file," ")

            # debugging limiting input to a single sample from Don McGee input dir
            #print ("Don Filter")
            #if not 'infomust' in file:
            #    continue

#            print("OPEN File ", file, " ")
            #print("OPEN File ", file, " ", file=sys.stderr)

            try:
                r = open(file, "r", encoding='cp850')

                tree = ET.parse(r)
                root = tree.getroot()

                #print("root",root,"tag",root.tag)
                #self.args.debug = True

                #############################
                # TESTSUITES - PLURAL
                #############################
                if root.tag == 'testsuites':
                    if self.args.debug:
                        print("PLURAL")

                    suiteCount:int = 0
                    #############################
                    # TESTSUITE - SINGULAR
                    #############################
                    for testsuite in root:
                        if testsuite.tag != 'testsuite':
                            print("Root child not testsuite, but",testsuite.tag,"instead")
                            continue

                        suiteCount += 1
                        myMap = self.processTestSuiteXML(propMap,testsuite)
                        if myMap is not None:
                            suiteMap = myMap
                            self.recordSuite(cqm,propMap,suiteMap)

                        if self.args.debug:
                            print("\t",suiteCount,"SUITE tag",testsuite.tag,"attrib",testsuite.attrib)
                        caseCount:int = 0
                        #############################
                        # TESTCASE
                        #############################
                        for testcase in testsuite:
                            if testcase.tag != 'testcase':
                                if testcase.tag != 'properties' and testcase.tag != 'system-out' and testcase.tag != 'system-err':
                                    print("Root child not testcase, but", testcase.tag, "instead")
                                continue
                            caseCount += 1
                            self.newTestCase()
                            if self.args.debug:
                                print("\t\t",caseCount,"CASE tag",testcase.tag,"attrib",testcase.attrib)

                            caseMap = self.processTestCaseXML(propMap,testcase)
                            if caseMap is not None:
                                ########################################
                                # Unexpected contents found - ran all sample inputs and none are found now
                                ########################################
                                childCount:int = 0
                                for child in testcase:
                                    childCount += 1
                                    if self.args.debug:
                                        print("\tChild tag", child.tag, "attrib", child.attrib)
                                    if child.tag == 'failure':
                                        self.processFailureXML(propMap,caseMap,child)
                                        caseMap['failed'] = str(True)
                                    elif child.tag == 'skipped':
                                        caseMap['skipped'] = str(True)
                                    elif child.tag == 'error':
                                        caseMap['error'] = str(True)
                                    else:
                                        print("CHILD1:tag",child.tag,"attrib",child.attrib)
                                self.recordCase(cqm,propMap,suiteMap,caseMap)

                elif root.tag == 'testsuite':
                    # Singular ROOT is the testsuite, no wrapping testsuites
                    if self.args.debug:
                        print ("SINGULAR.tag", root.tag, "attrib", root.attrib)

                    myMap = self.processTestSuiteXML(propMap,root)
                    if myMap is not None:
                        suiteMap = myMap
                        self.recordSuite(cqm,propMap,suiteMap)

                    for testcase in root:
                        if testcase.tag != 'testcase':
                            if testcase.tag != 'properties' and testcase.tag != 'system-out' and testcase.tag != 'system-err':
                                print("testsuite child not testcase, but",testcase.tag,"instead")
                            continue

                        if self.args.debug:
                            print("\tCASE tag", testcase.tag, "attrib", testcase.attrib)

                        self.newTestCase()
                        caseMap = self.processTestCaseXML(propMap, testcase)
                        if caseMap is not None:
                            childCount:int = 0
                            for child in testcase:
                                childCount += 1
                                if self.args.debug:
                                    print("\tChild tag", child.tag, "attrib", child.attrib)
                                if child.tag == 'failure':
                                    self.processFailureXML(propMap,caseMap,child)
                                    caseMap['failed'] = str(True)
                                elif child.tag == 'skipped':
                                    caseMap['skipped'] = str(True)
                                elif child.tag == 'error':
                                    caseMap['error'] = str(True)
                                else:
                                    print("CHILD2:tag",child.tag,"attrib",child.attrib)

                            self.recordCase(cqm,propMap,suiteMap,caseMap)


                else:
                    print("ERROR: UNEXPECTED Object at the root of XML tree")
                    continue

            except:
                traceback.print_stack()
                raise

    ############################################################################
    # This function is called to initialize CQM and perform all its setup tasks
    # if this function does not exit, when finished CQM is ready to accept
    # metrics for recording.
    ############################################################################
    def startRecording(self,propMap):

        # required
        testName             = dieIfNotSet("test_nm",propMap)
        email                = dieIfNotSet("support_email_id",propMap)
        departmentName       = dieIfNotSet("department_nm",propMap)

        # optional
        topic                = defaultIfNotSet("topic",propMap,None)
        #broker               = defaultIfNotSet("broker",propMap,None)

        userId               = defaultIfNotSet("user_id",propMap,None)
        typeCode             = defaultIfNotSet("test_type_cd",propMap,None)
        description          = defaultIfNotSet("test_desc",propMap,None)
        urlResult            = defaultIfNotSet("test_result_url_txt",propMap,None)
        resultCode           = defaultIfNotSet("test_result_cd",propMap,None)
        containerName        = defaultIfNotSet("container_nm",propMap,None)
        containerId          = defaultIfNotSet("container_id",propMap,None)
        productName          = defaultIfNotSet("tested_product_nm",propMap,None)
        productVersionNumber = defaultIfNotSet("tested_product_version_no",propMap,None)
        productTypeCode      = defaultIfNotSet("tested_product_type_cd",propMap,None)
        productPlatformCode  = defaultIfNotSet("product_platform_cd",propMap,None)
        productPackageCode   = defaultIfNotSet("product_package_cd",propMap,None)
        promotionStageCode   = defaultIfNotSet("promotion_stage_cd",propMap,None)
        retentionTime        = defaultIfNotSet("retention_tm",propMap,'2y')
        notification         = defaultIfNotSet("notification",propMap,None)
        secure               = defaultIfNotSet("secure",propMap,None)

        # list of env var names, or '*' or empty for none
        envVarList           = evalList(propMap["env_var_list"])

        projectList          = evalList(propMap["project_list"])
        releaseEventList     = evalList(propMap["release_event_list"])
        infrastructureList   = evalList(propMap["infrastructure_list"])
        customAttributeList  = evalList(propMap["custom_test_run_attribute_list"])

        # optional with defaults
        trace                = booleanDefaultIfNotSet("trace",propMap,False)
        verbose              = booleanDefaultIfNotSet("verbose",propMap,False)
        streaming            = booleanDefaultIfNotSet("streaming",propMap,False)
        normalize            = booleanDefaultIfNotSet("normalize",propMap,True)

        testRunName   = testName + "-" + CQMHelper.getTestRunUniqueTimestamp()
        #---------------------------------------------------------------------------
        # checking that runtime/date extension to be added to the test_name to make the
        # test_run_name is in the expected format. if not supply a date
        #---------------------------------------------------------------------------
        if "_runNameExt" in propMap and propMap["_runNameExt"] is not None:
            runNameExt = propMap["_runNameExt"] 
            if len(runNameExt) != 0:
                testRunName += "_"+str(runNameExt)

        # use current time unless passed via cmdline or defined in prop file.
        # users want time to default to first recorded time in the xml files not current time.
        if "test_run_start_dttm" in propMap:
            testStartTime = propMap["test_run_start_dttm"]
        else:
            testStartTime = CQMHelper.getCurrentFormattedTimestamp()                    # returns String

        propMap['test_run_nm'] = testRunName

        cqm = CQMHelper()
        
        if self.args.verbose:
            print("Beginning")

        if self.args.nogo:
            cqm.setTopic(None)
        else:
            cqm.setTopic(topic)

        # if streaming must call before initialize
        if streaming:
            cqm.setStreaming(streaming)

        # these are the 6 required fields that must be set before initialize is called
        cqm.setEmail(email)
        cqm.setDeptName(departmentName)
        cqm.setUserId(userId)

        cqm.setTestName(testName)
        cqm.setRunName(testRunName)
        cqm.setTestStartTime(testStartTime)                # accepts java.util.Date or String in correct format
        cqm.setRetentionTime(retentionTime)

        # the following fields are optional and may be called after initialize and before any metric collection calls
        cqm.setNormalizeErrors(normalize) 
        cqm.setTrace(trace) 
        cqm.setVerbose(verbose) 
        
        cqm.setTypeCode(typeCode)
        cqm.setDescription(description)
        cqm.setResultURL(urlResult)
        cqm.setResultCode(resultCode)
        cqm.setContainerName(containerName)
        cqm.setContainerId(containerId)
        cqm.setProductPlatformCode(productPlatformCode)
        cqm.setProductPackageCode(productPackageCode)
        cqm.setPromotionStageCode(promotionStageCode)
        cqm.setNotification(notification)

        if secure is not None and secure is True:
            cqm.setSecure()

        cqm.setTestedProduct(productName,productVersionNumber,productTypeCode)

        # lists
        cqm.setProjectList(projectList)
        cqm.setReleaseEventList(releaseEventList)
        cqm.setInfrastructureList(infrastructureList)
        cqm.setCustomAttributeList(customAttributeList)

        # this will throw if any settings are missing - no set calls other than metrics after this point
        # the env section initialization logic will ignore any env with null
        if len(envVarList) == 0:
            # This pathway defaults the an empty []
            cqm.initialize()
        else:
            if len(envVarList) == 1 and envVarList[0] == "*":
                # get full env from system env var
                # the None - argument IS VERY DANGEROUS and will attempt to capture EVERY env variable from the system
                # we find that many env vars contain illegal encodings for JSON
                cqm.initialize(None)
            else:
                envList = []
                for name in envVarList:
                    value = None
                    if name in os.environ:
                        value = os.environ[name]

                    if value is None or len(value) == 0:
                        value = "undefined"

                    value = CQMHelper.escapeForJSon(value)

                    envList.append([name,value])

                cqm.initialize(envList)

        return cqm

    ############################################################################
    # This method is given a value and attempts to convert it to seconds, depending
    # upon the input format. SAS reports elapsed times in either
    # sec.msec              1.23
    # min:sec.msec        1:1.23
    # hr:min:sec        1:1:1
    # hr:min:sec.msec   1:1:1.23
    # probably others with days, but have not observed
    # this converts all of these to seconds for easier time based comparisons
    ############################################################################
    def extractAsNumber(self, value):

        seconds = value

        #                 HH  :  MM  :  SS   . SS
        p = re.compile(r'(\d+):(\d\d):(\d\d)\.(\d\d)')
        m = p.match(value)
        if m:
            hr = int(m.group(1))
            minute = int(m.group(2))
            sec = int(m.group(3))
            frac = int(m.group(4))
            seconds = hr * 3600 + minute * 60 + sec + frac/100.0
        #                    HH  :  MM  :  SS
        else:
            p = re.compile(r'(\d+):(\d\d):(\d\d)')
            m = p.match(value)
            if m:
                hr = int(m.group(1))
                minute = int(m.group(2))
                sec = int(m.group(3))
                seconds = hr * 3600 + minute * 60 + sec
            #                    MM  :  SS   . SS
            else:
                p = re.compile(r'(\d+):(\d\d)\.(\d\d)')
                m = p.match(value)
                if m:
                    minute = int(m.group(1))
                    sec = int(m.group(2))
                    frac = int(m.group(3))
                    seconds = minute * 60 + sec + frac/100.0
                #                    MM  :  SS   
                else:
                    p = re.compile(r'(\d+):(\d+)')
                    m = p.match(value)
                    if m:
                        minute = int(m.group(1))
                        sec = int(m.group(2))

                        seconds = minute * 60 + sec

        #print("Save value as", seconds)
        return seconds

    ############################################################################
    # This function processes the data previously extracted from a testsuite
    # record and to convert it to CQM recordMetric calls. The various fields 
    # are taken from the map and converted to the appropriate metric type.
    #
    # Suites define the following fields
    #
    #    "errors"    => 0,
    #    "failures"  => 1,
    #    "hostname"  => 2,
    #    "name"      => 3,
    #    "skipped"   => 4,
    #    "tests"     => 5,
    #    "time"      => 6,
    #    "timestamp" => 7,
    ############################################################################
    def recordSuite(self,cqm,propMap,suiteMap):

        testName    = propMap["test_nm"]
        #testRunName = propMap["test_run_nm"]
        suiteName   = suiteMap["name"]
        timestamp   = suiteMap["timestamp"]

        aborted     = 0
        if "aborted" in suiteMap:
            aborted   = suiteMap["aborted"]

        # the last timestamp observed is used for recording end test time
        # unless passed in the cmdline or in the prop file
        if "test_run_end_dttm" not in propMap or propMap["test_run_end_dttm"] is None:
            if self.args.verbose:
                print("Set: last timestamp = ",timestamp)
            self.lastTimestamp  = timestamp

        # each of these is a metric
        errors      = "0" if "errors"   not in suiteMap else suiteMap["errors"]
        failures    = "0" if "failures" not in suiteMap else suiteMap["failures"]
        skipped     = "0" if "skipped"  not in suiteMap else suiteMap["skipped"]
        tests       = "0" if "tests"    not in suiteMap else suiteMap["tests"]
        time        = "0" if "time"     not in suiteMap else suiteMap["time"]
        aborted     = "0" if "aborted"  not in suiteMap else suiteMap["aborted"]

        if ":" in time:
            time = self.extractAsNumber(time)

        # some spock files contain this data - don't know if I should do anything with it yet
        #suiteId     = suiteMap["id"] if "id" in suiteMap else None
        #pkg         = suiteMap["package"] if "package" in suiteMap else None

        iteration   = 1

        suiteClass   = suiteName

        if self.args.debug:
            print("KEYS\n\t","\n\t".join(suiteMap.keys()))

        for key in suiteMap.keys():
            # each of these is expected and recognized
            # we want notification if something else appears
            if  key == "errors":
                pass
            elif  key == "failures":
                pass
            elif  key == "hostname":
                pass
            elif  key == "skipped":
                pass
            elif  key == "tests":
                pass
            elif  key == "time":
                pass
            elif  key == "name":
                pass
            elif  key == "timestamp":
                pass
            elif  key == "aborted":
                pass
            elif  key == "id":
                pass
            elif  key == "package":
                pass
            else:
                print("Unrecoginized testSuite key '",key,"'")

        # specialized math
        if failures is None or len(failures) == 0:
            failures = 0 
        if skipped is None or len(skipped) == 0:
            skipped = 0 
        if errors is None or len(errors) == 0:
            errors = 0 
        if aborted is None or len(aborted) == 0:
            aborted = 0 
        if tests is None or len(tests) == 0:
            tests = 0 
        successes = int(tests) - int(failures) - int(skipped) - int(errors)

        if self.args.verbose:
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Errors', "+str(errors)+")") 
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Failures', "+str(failures)+")")
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Tests Skipped', "+str(skipped)+")")
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Tests', "+str(tests)+")")
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Successes', "+str(successes)+")")
            print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Elapsed Time', "+str(time)+")")
            #print("cqm.recordMetric('"+testName+"---"+suiteName+"', '"+suiteClass+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Total Tests Aborted', "+str(aborted)+")")

        # the one shot append makes CQM treat these as a batch
        cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Errors", errors)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Failures", failures)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Tests Skipped", skipped)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Tests", tests)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Successes", successes)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Elapsed Time", time)
        cqm.setOneShotAppend() ; cqm.recordMetric(testName+"---"+suiteName, suiteClass, iteration, timestamp, timestamp, "Total Tests Aborted", aborted)

    ############################################################################
    # 
    ############################################################################
    def getIteration(self,propMap,suiteMap,caseMap):
        # overridable by subclasses with specific needs
        return 1

    ############################################################################
    # This function processes the data previously extracted from a testcase
    # record and to convert it to CQM recordMetric calls. The various fields 
    # are taken from the map and converted to the appropriate metric type. Note
    # that this method also is passed a reference to the containing testsuite
    # for constructing a proper testLevelPath.
    #
    # Cases define the following fields
    #    "classname" => 0,
    #    "name"      => 1,
    #    "time"      => 2,
    ############################################################################
    def recordCase(self,cqm,propMap,suiteMap,caseMap):

        # from test
        testName     = propMap["test_nm"]
        #testRunName  = propMap["test_run_nm"]
        # from suite
        suiteName    = suiteMap["name"]
        timestamp    = suiteMap["timestamp"]
        # from case
        caseName     = caseMap["name"]
        if 'classname' in caseMap:
            className    = caseMap["classname"]
        else:
            className    = ""

        # this term is optional
        priorityCode = None
        if 'priority' in caseMap:
            priorityCode = caseMap["priority"]

        # each of these is a metric
        if 'time' in caseMap:
            time        = caseMap["time"]
        else:
            time        = suiteMap["time"]

        # if time is empty then set it to 0
        if not time:
            time = "0"

        if ":" in time:
            time = self.extractAsNumber(time)

        iteration = self.getIteration(propMap, suiteMap, caseMap)

        if self.args.debug:
            print("KEYS\n\t"+"\n\t".join(caseMap.keys()))

        for key in caseMap.keys():
            # each of these is expected and recognized
            # we want notification if something else appears
            if key == "classname":
                pass
            elif key == "name":
                pass
            elif key == "time":
                pass
            elif key == "priority":
                pass
            elif key == "failure":
                pass
            elif key == "error":
                pass
            elif key == "skipped":
                pass
            elif key == "aborted":
                pass
            elif key == "failed":
                pass
            else:
                print("Unrecoginized testCase key '"+key+"'")

        if priorityCode is not None:
            cqm.setPriorityCode(priorityCode)

        # from the spock input file, it looks like if the testcases are run sequentially
        # then the start time for each testcase would be the timestamp below plus
        # the sum of the time(elapsed) for each testcase. However, that would mean
        # the complex logic of turning the timestamp into epoch seconds and adding a
        # small fraction and converting it back without error. So for now we will 
        # ignore that enhancement

        if 'failure' in caseMap or 'failed' in caseMap or 'error' in caseMap:
            passed = False
        else:
            passed = True

        errors = self.setAnyCustomAttributesAndReturnErrors(cqm,propMap,suiteMap,caseMap)
        #print("ERRORS:",errors)

        if 'skipped' in caseMap:
            if self.args.verbose:
                print("cqm->recordMetric('"+testName+"---"+suiteName+"---"+caseName+"', '"+className+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Skipped Flag', "+str(True)+")")

            cqm.recordMetric(testName+"---"+suiteName+"---"+caseName, className, iteration, timestamp, timestamp, "Skipped Flag", True, errors)
        else:
            if self.args.verbose:
                print("cqm->recordMetric('"+testName+"---"+suiteName+"---"+caseName+"', '"+className+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Passed Flag', "+str(passed)+")")
                print("cqm->recordMetric('"+testName+"---"+suiteName+"---"+caseName+"', '"+className+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Elapsed Time', "+str(time)+")")

            # the one shot append makes CQM treat these as a batch
            cqm.recordMetric(testName+"---"+suiteName+"---"+caseName, className, iteration, timestamp, timestamp, "Passed Flag", passed, errors)
            cqm.setOneShotAppend(); cqm.recordMetric(testName+"---"+suiteName+"---"+caseName, className, iteration, timestamp, timestamp, "Elapsed Time", time, errors)

        # 'pass fail skip code' metric
        pfsCode:str
        if 'skipped' in caseMap:
            pfsCode = 'skip'
        else:
            if passed:
                pfsCode = 'pass'
            else:
                pfsCode = 'fail'

        if self.args.verbose:
            print("cqm->recordMetric('"+testName+"---"+suiteName+"---"+caseName+"', '"+className+"', "+str(iteration)+", "+timestamp+", "+timestamp+", 'Pass Fail Skip Code', "+pfsCode+")")

        cqm.setOneShotAppend(); cqm.recordMetric(testName+"---"+suiteName+"---"+caseName, className, iteration, timestamp, timestamp, "Pass Fail Skip Code", pfsCode, errors)

    ############################################################################
    # subclass is expected to make call to setCustomAttribute and return any
    # errors to be recorded. By default failure messages will be recorded in
    # the error processing parts of CQM unless overridden by the subclass, if
    # the subclass opts to return None from this method the errors will not be
    # captured.
    ############################################################################
    def setAnyCustomAttributesAndReturnErrors(self,cqm,propMap,suiteMap,caseMap):

        #---------------------------------------------------------------------------
        # we collect extracts from the failure/error text and save in custom attr here
        #---------------------------------------------------------------------------
        if self.customAttrDoc is not None and len(self.customAttrDoc) != 0:

            # don't record empty record
            if len(self.customAttrDoc) > 0:
                attrList = [['limitCause',self.customAttrDoc],]

                #print("customAttrDoc\n",self.customAttrDoc,"\nend")

                cqm.setMetricCustomAttributeList(attrList)

        #---------------------------------------------------------------------------
        # overridable by subclasses with specific needs
        # caseMap['failure'] is populated by the superclass storeFailureData
        # but nothing is done with it unless this method stores some part of
        # it custom attributes or returns it as an error string to store in the
        # errors structures.
        #---------------------------------------------------------------------------
        if 'failure' in caseMap:
            errors = caseMap['failure']
            if len(errors) > 0:
                return errors

        return None

    ############################################################################
    # This function returns:
    #     - if the input is a directory - then it returns the list of files in 
    #        the given input directory that have the .xml extension.
    #     - if the input is a file - then it returns it
    ############################################################################
    def getFiles(self, myInput):
        if os.path.isfile(myInput):
            return [ myInput ]
        else:
            return glob.glob(myInput+"/*.xml")

############################################################################
# Class Ends Here
############################################################################

############################################################################
# Python dates generated with time.time() are epoch times with microseconds
# appended. The floating point representations are fine for math but not the
# expected format by the broker. This method converts any timestamp in epoch
# time format to the expected format. If the timestamp is None or empty it 
# will use the current time. If the format is not a float, an exception is
# raised and it is assumed that the format is already in the YYYYMMDDTHHMMSS.sssZ
# format or one of its equivalents.
############################################################################
def properDate(timestamp):

    if timestamp is not None and len(timestamp.strip()) == 0:
        timestamp = None

    if timestamp is None:
        timestamp = CQMHelper.getCurrentFormattedTimestamp()    # returns String
    else:
        # checking for python time.time() epoch time values, if already formatted
        # correctly it will throw
        try:
            # attempt to convert epoch timestamps to human timestamps
            timestamp = CQMHelper.getFormattedTimestamp(float(timestamp))    # returns String
        except:
            # probably already in date format
            #ignore=True
            pass

    return timestamp

############################################################################
# There are certain CQM properties that are absolutely required. During the
# CQM initialization, when these are being set, the setter methods use this
# function to cause the program to terminate if a required field is missing.
############################################################################
def dieIfNotSet(name, myMap):

    value = None
    if name in myMap:
        value = myMap[name]
        value = value.strip()

    if value is None or len(value) == 0:
        raise RuntimeError("'"+name+"' was not defined in properties file\nMapKeys\n\t" + '\n\t'.join(myMap.keys()))
    
    return value

############################################################################
# This function is used to retrieve a CQM property from a map and if not 
# set provide a default. This is used for the boolean properties where a
# value of 0 or 1 is expected and it cannot be left blank.
############################################################################
def defaultIfNotSet( name, myMap, default ):
    value = None
    if name in myMap:
        value = myMap[name]
        if value is not None:
            value = value.strip()

    if value is None or len(value) == 0:
        value = default

    return value

############################################################################
# This function is used to retrieve a CQM property from a map and if not 
# set provide a default. This is used for the boolean properties where a
# value of 0 or 1 is expected and it cannot be left blank.
############################################################################
def booleanDefaultIfNotSet( name, myMap, default ):
    value = None
    if name in myMap:
        value = myMap[name]
        value = value.strip()

    if value is None or len(value) == 0:
        value = default

    if value == "0" or value == 0:
        value = False
    else:
        value = True

    return value

############################################################################
# This function is used to process CQM's special list formats. These are 
# somewhat tricky and are stored in PERL's unique form for initializing an
# array of arrays. This evals the expression to let PERL do the work of 
# constructing the objects from the string form.
############################################################################
def evalList(value):
    if value is not None:

        value = value.strip()
        vLen = len(value)
        if vLen == 0:
            return []

        # If a Perl properties file format is accidentally used convert it to a python format
        if value[0] == '(':
            value = '[' + value[1:-1] + ']'

        return eval(value)
    
    return []


############################################################################
# This function simply reads a file, ignoring comment lines and blank lines
# and extracting key=value information and building a hashMap from that and
# returning it. Care is taken to ensure the strings are trimmed and have no
# leading and trailing spaces (or newlines) and no extra double quotes.
############################################################################
def readProperties(propFile):
    global verbose
    global debug

    if verbose:
        print("\t",propFile)

    try:
        r = open(propFile)
        slurp = r.readlines()
        r.close()
    except:
        traceback.print_stack()
        raise

    myMap = {}
    for line in slurp:
        line = line.strip()
        if len(line) == 0:
            continue    # skip blank lines
        if line.startswith("#"):
            continue    # skip if starts with comment

        if debug:
            print("\t\tLine: ",line)

        temp = line.split("=")
        key = temp[0].strip().strip('\"')
        value = temp[1].strip().strip('\"')

        myMap[key] = value

        if debug:
            print("\t\t",key,"\t\t=>\t\t",value)
    
    return myMap

############################################################################
# The main driver which is responsible for argument processing
############################################################################
def main(parserObj,argv):
    global verbose
    global debug

    defaultPropFile = "spock.py.properties"

    # declare an empty Map
    propMap  = {}

#    dir = "."
#    testName = None
#    verbose = False
#    debug = False
#    startTime = None
#    endTime = None
#    lastTimestamp = None

    useProp = True

    # Setting up arguments to accept via command-line
    parser= argparse.ArgumentParser()
#    parser.add_argument('-h', '--help', action='help', help="Print help text")
    parser.add_argument('-d', '--debug', action='store_true', help="Enable debug output")
    parser.add_argument('-v', '--verbose', action='store_true', help="Enable verbose output")
    parser.add_argument('-xml', '--xml', action='store_true', help="Use a default python XML parser that can handle wild file formatting", default=False)
    parser.add_argument('-lxml', '--lxml', action='store_true', help="Use a 3rd party LXML parser that can handle wild file formatting", default=False)
    parser.add_argument('-nogo', '-noGo', '--nogo', action='store_true', help="Excute but do not post to CQM")
    parser.add_argument('-show',   action='store_true', help='Print the resulting JSON')
    parser.add_argument('-noprop', action='store_true', help="Indicates that no property files is being used. All values set via cmd-line.")
    parser.add_argument('-conf', '-config', '-configdir', dest='configDir', help="Name of config directory")
    parser.add_argument('-p', '-prop', '-propFile', '-properties', dest='propFile', help="Path to properties file")
    parser.add_argument('-dir', '-in', '-indir', '-input', dest='directory', help="Directory containing spock output files", required=True)
    parser.add_argument('-t', '-test', '-testName', '-testname', dest='test_nm', help='Specify the test name', required=True)
    parser.add_argument('-rnx', '-runnameext', '-runNameExt', dest='runNameExt', help='Used to ensure uniqueness of test_run_name by allowing use to add a suffix string.')

    # Replaces an entry in the properties file. 2 args required, first is the key, second is the new value.
    # Example value in properties file: test_run_start_dttm = 20945720195792
    # --replace_arg test_run_start_dttm $new_start_dttm --replace_arg test_run_end_dttm $new_end_dttm
    # Any values with a space need to be in quotes
    parser.add_argument('-replace', '--replace_arg', nargs=2, action='append', default=[], help="Same as '-set', Replaces an argument with the given 'k v' values. Example:\
        --replace_arg test_desc \"New Test Description\" --replace_arg test_type_cd \"Ranorex\"\
        Can be used multiple times.",
        metavar=('PROP_KEY', 'PROP_VALUE'))
    parser.add_argument('-set', '--set', '--set_arg', nargs=2, action='append', default=[], help="Sets and overrides property file values with the given 'k v' values. Example:\
        -set test_desc \"New Test Description\" -set test_type_cd \"Ranorex\"\
        Can be used multiple times.",
        metavar=('PROP_KEY', 'PROP_VALUE'))
    parser.add_argument('-clear', '--clear_list', action='append', default=[], help="Clears a list of any values in the properties file")
    parser.add_argument('-append', '--append_list', nargs='*', action='append', default=[],
    help="Appends values to a list in the properties file. 2 or 3 values are accepted. Example:\
        --append_list env_var_list env_var --append_list custom_test_run_attribute_list attr_name3 attr_val4\
        The above would add env_var to the env_var_list, and attr_name3:attr_val4 to the custom_test_run_attribute_list")

    # Store arguments into args.[Var_Name] namespace
    args = parser.parse_args()

    # Unclear what this does
    if args.show:
        CQMHelper.setShow()

    if args.noprop:
        useProp = False

    if not os.path.exists(args.directory):
        raise RuntimeError("-dir directory specified ",args.directory," does not exist")

    if args.test_nm is None:
        raise RuntimeError("USAGE: program requires -testname 'name' argument")


    spock = parserObj.setup(args)

    # also set global variables as well
    verbose       = args.verbose
    debug         = args.debug

    # loading of properties file can be disabled from the cmd-line args
    if useProp:
        files = []
        if args.configDir is not None:
            files.append(f"{args.configDir}/{args.propFile}")
            files.append(f"{args.configDir}/conf/{args.propFile}")

        files.append( args.propFile )
        files.append( "conf/" + args.propFile )

        found = False
        for f in files:
            if os.path.exists(f):
                found = True
                propMap = readProperties(f)
                break

        if not found:
            # ternary operator equivalent
            modifier = ("Default","Specified")[args.propFile == defaultPropFile]
            raise RuntimeError(modifier+" properties file '"+args.propFile+"' does not exist. Current directory is ",os.getcwd(),"")
            #sys.exit(0)

    spock.propMap["test_nm"] = args.test_nm
    propMap["test_nm"] = args.test_nm

    if args.runNameExt is not None:
        if spock.verbose:
            print("Record-Property ","test_run_nm-extension"," = ", args.runNameExt, "// Override")
        spock.propMap["_runNameExt"] = args.runNameExt
        propMap["_runNameExt"] = args.runNameExt

#    print("ARGS",args)

    # For loop to wipe out a given list to empty
    for l in args.clear_list:
        print(f"Record-Property {l} cleared of existing values // Override")
        propMap[l] = "[ ]"

    # For each k,v we got where we want to replace/set the value from command line...
    for entry in args.replace_arg:
        k, v = entry[0], entry[1]
        if v == "None" or v == "none" or v == "null" or v == "nil" or v == "undef":
            v = None
        print(f"Record-Property {k} = {v} // Override")
        propMap[k] = v

    # For each k,v we got where we want to replace/set the value from command line...
    for entry in args.set:
        k, v = entry[0], entry[1]
        if v == "None" or v == "none" or v == "null" or v == "nil" or v == "undef":
            v = None
        print(f"Record-Property {k} = {v} // Override")
        propMap[k] = v
        if k == 'test_run_end_dttm':
            spock.lastTimestamp = v

    # Handle appending k=v pairs to a list in the prop file
    for entry in args.append_list:
        l, k = entry[0], entry[1]
        # Locate the last ], so insert our new k=v pair just before it
        index = propMap[l].rfind(']')
        if len(entry) != 2 and len(entry) != 3:
            raise IndexError(f"Invalid number of values passed to --append_list: {entry}")
        if len(entry) == 2:
            print(f"Record-Property {l} + {k} // Override")
            new_entry = f'"{k}"'
            if l not in propMap:
                propMap[l] = ""
            if index == -1:
                propMap[l] = "[ ]"
                index = 2
            if propMap[l].find('"') != -1:
                new_entry = f", {new_entry}"
            propMap[l] = propMap[l][:index] + new_entry + propMap[l][index:]
        if len(entry) == 3:
            # Store the list we are appending to, the new Key to append, and the Value to assign to l k v 
            v = entry[2]
            if v == "None" or v == "none" or v == "null" or v == "nil" or v == "undef":
                v = None
            print(f"Record-Property {l} + {k}:{v} // Override")
            # new string to add
            new_kv = f'["{k}",\t"{v}"]'
            # get index of final ]
            if l not in propMap:
                propMap[l] = ""
            # If this is an empty entry (no ] to be found), create it
            if index == -1:
                propMap[l] = "[ ]"
                index = 2
            # If the entry exists, we are adding , {new_k=v_pair},
            if propMap[l].find('"') != -1:
                new_kv = f", {new_kv}"
                if new_kv == "None" or new_kv == "none" or new_kv == "null" or new_kv == "nil" or new_kv == "undef":
                    new_kv = None
            # Add our new k,v pair to the list at Index
            propMap[l] = propMap[l][:index] + new_kv + propMap[l][index:]

    files = spock.getFiles(args.directory)

#    print("PROPMap",propMap)

    spock.process(propMap, files)

############################################################################
# the only immediately executable lines in this file that start the whole
# process
############################################################################
# Launch main - the launch main supplies the parser implementation class
# to avoid having to repeat all the cmd line arg parsing in main, and to 
# allow for easier subclassing implementations
############################################################################
if __name__ == "__main__":
    # the parser class is passed from here
    main(SpockCQMParser(),sys.argv[1:])
