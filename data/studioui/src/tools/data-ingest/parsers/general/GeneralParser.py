import argparse
import sys
import os
import csv


############################################################################
# Jmeter CSV input file
# Created by: Nabil Hoyek and Scott Waldon
#
# https://www.tutorialspoint.com/jmeter/jmeter_listeners.htm
#
# CSV Log format
#
# The CSV log format depends on which data items are selected in the configuration.
# Only the specified data items are recorded in the file. The order of appearance
# of columns is fixed, and is as follows âˆ’
#
# Field	Description	Value Example
#  0: timeStamp	in milliseconds since 1/1/1970	1354223881017
#  1: elapsed	in milliseconds	1858
#  2: label	sampler label	HTTP Request
#  3: responseCode	e.g. 200, 404	200
#  4: responseMessage	e.g. OK	OK
#  5: threadName		Thread Group 1-1
#  6: dataType	e.g. text	text
#  7: success	true or false	true
#  8: failureMessage	if any
#  9: bytes	number of bytes in the sample	34908
# 10: grpThreads	number of active threads in this thread group	1
# 11: allThreads	total number of active threads in all groups	1
# 12: URL		http://tutorialspoint.com
# 13: Filename	if Save Response to File was used
# 14: latency	time to first response	132
# 15: encoding		utf-8
# 16: SampleCount	number of samples (1, unless multiple samples are aggregated)	1
# 17: ErrorCount	number of errors (0 or 1, unless multiple samples are aggregated)	0
# 18: Hostname	where the sample was generated	LaptopManisha
# 19: IdleTime	number of milliseconds of 'Idle' time (normally 0)
# 20: Variables	if specified
#
#----------------------------------------------------------------------------
# how to map to CQM TSV file
#----------------------------------------------------------------------------
# label     -> (0) could be part of testLevelPath
# FileName ->  (0,1) Candidate for testlevelPath
#
# timestamp -> StartTime (3)
#
# elapsed   -> Metric Value (6) AND Metric Name 'Elapsed Time'
# responseCode -> Metric Value (6) AND Metric Name 'Http Status Code'
# Sucess ->     Metric Value (6) AND Metric Name 'Status' or 'Passed Flg' or 'Pass Fail Skip Code'
# URL -> Metric Value (6) Metric Name 'URL'
# SampleCount -> Metric Value (6) AND Metric Name 'Total Tests'
# ErrorCount ->Metric Value (6) AND Metric Name 'Total Errors'
#
# threadName -> Mapping (8) to an integer -> SegmentValue column -> 1..9999
# FailureMessage -> ErrorString (9)
#
# Latency -> Custom ['Latency', 'value' ]
# Hostname -> custom, not really useful
#
# Idle Time
# (optional) set of variable -> Candidates for CUSTOM
#
#----------------------------------------------------------------------------
# How to express as a sequence of command line args
#----------------------------------------------------------------------------
# Assumptions   $dir and $file as well as $bdir and $bfile - the b* version are the basename only removing all parent directory info
#   1) you have a directory name (could represent a testsuite)
#   2) that directory contains a set of files to process (each file could represent testcase or testsuite depending)
#   3) within each file, each line could represent a testcase or just metrics to record
#
# python nabilParser.py                 \
#             -in jmeter.csv            \
#             \
#             -tms 0                    \
#             -tm 'Elapsed Time' 1      \
#             -tm 'Http Status Code' 3  \
#             -tm 'Status' 4            \
#             -tm 'Passed Flg' 7        \
#             -tm 'URL' 12              \
#             -tm 'Total Tests' 16      \
#             -tm 'Total Errors' 17     \
#             \
#             -cm 'Latency' 14
#             \
#             -tl '$file;2'             \
#             -tc '@myTestClass'
#               -- or --
#             -tc 15
#
#----------------------------------------------------------------------------
# interpretation of args
#----------------------------------------------------------------------------
#           -in   - input file (in this case jmeter.csv)
#           -out  - output file (CQM TSV formatted file)
#           -tms  - test_metric_start_dttm
#           -tm   - 2 argument parameter, the first is the CQM Metric Name the second is the column to get the value from
#           -cm   - 2 argument parameter, the first is the CQM Custom Metric Name the second is the column to get the value from
#           -tl   - single argument contains field numbers and/or $file/$dir values separated by ';' which are combined to make test_level_path
#           -tc   - single argument contains either column index or @some-string to use instead - first removing the string
#############################################################################

class NabilParser:

    ############################################################################
    # CTOR
    ############################################################################
    def __init__(self, args):
        
        # I find that saving the post parsed command line args in the class
        # I don't have to pass particular values thru tons of stack frames
        # but just access self.args whenever I need it.
        self.args = args
        self.outputFile = None

        if self.args.debug:
            print("This is self.arg contents: ",self.args)

        pass

    ############################################################################
    # Your main parsing function
    ############################################################################
    def doWork(self):
        if self.args.verbose:
            print("Verbose Example input file is ",self.args.inFile)
            
        # these values are the substitution values used in the -tl (testLevel) "0;$file;$dir;4;$bfile;10"
        # split file extention and only keep the file name
        file = os.path.splitext(self.args.inFile)[0]
        dirName = os.path.dirname(self.args.inFile)


        # keep only the basenames for each of the above
        bfile = os.path.basename(file)
        bdir = os.path.basename(dirName)
        bdir2 = os.path.basename(os.path.dirname(dirName))
        bdir3 = os.path.basename(os.path.dirname(os.path.dirname(dirName)))
        
        if self.args.debug:
            print("Substitution Variables")
            print("\t","dir",dirName)
            print("\t","bdir",bdir)
            print("\t","bdir2",bdir2)
            print("\t","bdir3",bdir3)
            print("\t","file",file)
            print("\t","bfile",bfile)
            print()
            print("\t","Debug dump of all args:")
            print("\t","\t","hasHdr",self.args.hasHeader)
            print("\t","\t","userOrThreadId",self.args.userThreadId)
            print("\t","\t","testMetricStart",self.args.testMetricStart)
            print("\t","\t","testLevel",self.args.testLevel)
            print("\t","\t","testClass",self.args.testClass,"can be a number or value if starts with @value")
            print("\t","\t","testMetric (Set)",self.args.testMetric)
            print("\t","\t","customMetric (Set)",self.args.customMetric)
            print()
            print()

        # do parser work here
        # These are the columns you must produce
        # testLevelPath, testClass, iterationNum, StartTime, EndTime, MetricName, MetricValue, Priority, SegmentValue, ErrorString( if any), Custom Attribute( if any)
        # 0              1          2             3          4        5           6            7         8             9                     10

        # e.g. something like this
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'Elapsed Time' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'Http Status Code' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'Status or Passed Flg' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'URL' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'Total Tests' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]
        #label | filename  ?label or filename?  1..N, timestamp, ?(starttime + elasped) 'Total Errors' val p1 1 FailureMsg\ntwo\nThree[["Latency", "Value"], ["Hostname", "Value"]]

        count = 0
        metrics = 0
        #open output file for write
        with open(self.args.outFile, 'w', newline='') as self.outputFile:
            with open(self.args.inFile, newline='') as csvfile:
                data = list(csv.reader(csvfile))
                if self.args.hasHeader:
                    data.pop(0)

                for row in data:
                    count += 1
                    #if count > 2:
                    #    print("early exit")
                    #    sys.exit(0)
                    #print (row)

                    metrics += self.processRow(row,dirName,file,bdir,bdir2,bdir3,bfile)
                    # add final newline to TSV output file
                    #print("\n",file=self.outputFile)

        if self.args.verbose:
            print("Processed",count,"records and",metrics,"metrics")
        pass


    ############################################################################
    ##       
    ############################################################################
    def processRow(self,row,dirName,file,bdir,bdir2,bdir3,bfile) -> int:

        count = 0
        if str(self.args.testClass).isnumeric():
            testClass = row[int(self.args.testClass)]
        else:
            testClass = self.args.testClass
        timeStamp = row[int(self.args.testMetricStart)]
        #elapsedTime = 
        definition = self.args.testLevel  #i.e. $file;2
        parts = definition.split(";")   #split based on ; delimiter 
        testLevel = ""
        for term in parts:
            if len(testLevel) != 0:
                testLevel += '|'

            if term == "$file":
                testLevel += file
                
            elif term == "$bfile":
                testLevel += bfile
                
            elif term == "$dir":
                testLevel += dirName
                
            elif term == "$bdir":
                testLevel += bdir

            elif term == "$bdir2":
                testLevel += bdir2

            elif term == "$bdir3":
                testLevel += bdir3

            else:
                testLevel += row[int(term)]                

        if self.args.errorColumn is not None:
            errorString = row[int(self.args.errorColumn)]
        else:
            errorString = ""

        cmList = []
        for cm in self.args.customMetric:
            metricName = cm[0]
            metricValueColumn = cm[1]
            metricValue = row[int(metricValueColumn)]
            cmList.append([metricName,metricValue])
        
        for tm in self.args.testMetric:
            count += 1
            metricName = tm[0]
            metricValueColumn = tm[1]
            metricValue = row[int(metricValueColumn)]
            
            self.generateMetric("TM",testLevel,timeStamp,testClass,metricName,metricValue,cmList,errorString)

        return count

    ############################################################################
    # The standard TSV input format is
    # ===========================================================================
    # testLevelPath, testClass, iterationNum, StartTime, EndTime, MetricName, MetricValue, priority, segmentValue, ErrorString (if any), Custom Metrics (list if any)
    # ===========================================================================
    # testLevelPath = tsv[0].strip()  # String
    # testClass = tsv[1].strip()  # String
    # iterationNum = tsv[2].strip()  # Integer
    # startTime = tsv[3].strip()  # String - timestamp
    # endTime = tsv[4].strip()  # String - timestamp
    # metricName = tsv[5].strip()  # String
    # metricValue = tsv[6].strip()  # String
    # # set defaults if not set
    # priority = None
    # segmentValue = None
    # errors = None
    # custom = None
    ##
    ############################################################################
    def generateMetric(self,typeCD,testLevel,timeStamp,testClass,metricName,metricValue,cmList,errorString):

        iterationNum=1
        segmentValue=""     # same as Null
        priority=""         # same as Null

        if self.args.debug:
            print("GENERATE...",(typeCD+":"),testLevel,testClass,iterationNum,timeStamp,timeStamp, \
                    metricName,metricValue,priority,segmentValue,errorString,cmList)

        #writing the tsv
        print(      testLevel,
               "\t",testClass,
               "\t",iterationNum,
               "\t",timeStamp,
               "\t",timeStamp,
               "\t",metricName,
               "\t",metricValue,
               "\t",priority,
               "\t",segmentValue,
               "\t",errorString,
               "\t",cmList,
               file=self.outputFile)

############################################################################
#
############################################################################
def main(args):
    # Setting up arguments to accept via command-line
    parser = argparse.ArgumentParser()
    parser.add_argument('-debug', '-d', '--debug', action='store_true', help="Enable debug output")
    parser.add_argument('-verbose', '-v', '--verbose', action='store_true', help="Enable verbose output")
    parser.add_argument('-jmeter', '-j', '--jmeter', action='store_true', help="parsing jmeter csv as input file")
    parser.add_argument('-rick', '-r', '--rick', action='store_true', help="parsing rick's csv as input file")


    # you may need to know this to know whether or not to skip first row
    parser.add_argument('-hasHeader', '-has', '-hdr', action='store_true',  help="Indicates that the raw input file contains a header row", required=False, default=False)

    parser.add_argument('-ut', '-user', '-thread', dest='userThreadId',  help="Indicates id associated with the user or thread ", required=False, default=None)

    parser.add_argument('-in', '-input', dest='inFile', help="Log or CSV File containing input data to parse", required=True)
    parser.add_argument('-out', '-output', dest='outFile', help="Output CQM TSV Parser input .tsv file format", required=True)

    # Just based upon your earlier sample
    parser.add_argument('-tms',     '-testMetricStart', dest='testMetricStart',            help="Column containing the test metric start time in the raw input",     required=False, default=-1)
    parser.add_argument('-tl',      '-testlevel',       dest='testLevel',                  help="Column containing the values to be used to construct the test level. semicolon separated list of column numbers and $file or $dir",      required=False, default=-1)
    parser.add_argument('-tc',      '-testclass',       dest='testClass',                  help="Column or @value containing the string to be used in the testClass field",      required=False, default=None)
    parser.add_argument('-ec',      '-errorColumn',     dest='errorColumn',                help="Column containing the string to be used in the error text field",      required=False, default=None)

    # these both take 2 args, but may occur as many times as needed in the command line
    parser.add_argument('-tm',      '-testMetric',      dest='testMetric',      action='append', nargs=2, metavar=('name','col'), help="Argument defining Metric Name and column in raw input",required=False)
    parser.add_argument('-cm',      '-customMetric',    dest='customMetric',    action='append', nargs=2, metavar=('name','col'), help="Argument defining Custom Metric Name and column in raw input", required=False)

    # These would be possible shortcuts for certain common CQM metrics and would only require 1 args since the metric name is well known
    #parser.add_argument('-elapsedTimeCol', '-e', '-eCol', '-elapsedTime',    dest='elapsedTimeCol', help="Column containing the elapsedTime field in the raw input", required=True,  default=-1)
    #parser.add_argument('-statusCodeCol',  '-sc','-statusCol', '-statusCode', dest='statusCodeCol',    help="Column containing the statusCode value field in the raw input", required=False,  default=-1)
    #parser.add_argument('-passFailCol',    '-pf','-pfCol',   dest='passFailCol',    help="Column containing the passFail field in the raw input",    required=False, default=-1)

    # Store arguments into args.[Var_Name] namespace
    args = parser.parse_args(args)

    if args.jmeter:
        args.hasHeader = True
        args.testLevel = "$bdir3;$bdir2;$bdir;$bfile;2"
        args.testMetricStart = 0 
        args.testMetric = [["Elapsed Time", "1" ], ["Status", "4"], ["Passed Flag", "7"], ["URL", "13"]]
        args.customMetric = [["Latency", "14" ],["IdleTime", "15" ],["Connect", "16" ],["bytes", "9" ],["sentBytes", "10"],["ResponseMessage", "4" ]]
        args.userThreadId = 12
        args.testClass = 5
        args.errorColumn = 8

    if args.rick:
        args.hasHeader = True
        args.testLevel = "0;1"
        args.testMetricStart = 0
        args.testMetric = [["Elapsed Time", "1" ]]
        args.customMetric = [["Avg Memory (kB)", "4" ],["Avg Page Reclaims", "5" ],["Avg Voluntary Context Switches", "6" ],["Avg Involuntary Context Switches", "7" ]]
        args.testClass = 2

    if not os.path.exists(args.inFile):
        # This should write to a report file
        raise RuntimeError("-inFile file specified ", args.inFile, " does not exist")

    if os.stat(args.inFile).st_size == 0:
        print("Input file -inFile is empty '" + args.inFile + "'")
        sys.exit(1)

   
    nabilParser = NabilParser(args)
    nabilParser.doWork()

############################################################################
############################################################################
if __name__ == "__main__":
    main(sys.argv[1:])
