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

import sys, argparse, time, re, os, traceback, glob, json

from datetime import datetime
from typing import NewType

#sys.path.insert(1, os.getcwd()+'/../../helpers/python')
#print(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(1, os.path.dirname(os.path.realpath(__file__))+'/data-ingest/helpers/python')

# fall back - these two lines let me run it from the spockParser directory
# if they break your execution path, just comment them out
sys.path.insert(1, os.getcwd()+'/../../helpers/python')
sys.path.insert(1, os.getcwd()+'/.')

from CQMHelper import CQMHelper

sys.path.insert(1, os.path.dirname(os.path.realpath(__file__))+'/data-ingest/parsers/spock')
from spockParser import main, SpockCQMParser

#CQMHelper.setRegExNormalizationDir(os.path.dirname(os.path.realpath(__file__))+"/../../helpers/shared")
CQMHelper.setRegExNormalizationDir(os.path.dirname(os.path.realpath(__file__))+"/data-ingest/helpers/shared")
CQMHelper.setAugmentHelper("spock-sdstest")

import spockParser

global uniqKeyMap 
uniqKeyMap = {}

############################################################################
#
############################################################################
class sdstestCQMParser(SpockCQMParser):

    ############################################################################
    # CTOR - for this class, it requires the testName which is both saves as a 
    # field and stuffs into the properties map as if it read it from the prop file
    ############################################################################
    def __init__(self):
        SpockCQMParser.__init__(self)
        pass

    ############################################################################
    # called for every key/value pair found in the failure line record
    ############################################################################
    def storeFailureData(self,caseMap,line):
        parts = line.split("\n")

        attrMap = {}
        mapKey = None
        for part in parts:

            part = part.strip()

            # skip blank lines - there is an empty line getting past this test
            if len(part) == 0:
                continue

            # paranoia test
            # skip line if it does not contain =
            if part.find("=") == -1:
                continue

            if self.debug:
                print("\t\tPART: '",part,"'")

            # make only 1 split but into 2 parts
            temp = part.split("=",1)

            key = temp[0].strip().strip('"')
            value = temp[1].strip().strip('"')

            #===========================================================================
            # save mapKey, this is usually the last element on the line
            # Normal values are DIFF, NoRslt, ABEND
            #===========================================================================
            if key == 'key':
                mapKey = value
             
            #===========================================================================
            # the type value is implied by the mapKey value, and is therefore skipped
            # if you want to include the 'type' value then comment this block
            #===========================================================================
            if key == 'type':
                continue

            #===========================================================================
            # If this is the first failure encountered in this testCase, create the 
            # map entry and associate it with the testCase
            #===========================================================================
            if 'failure' not in caseMap:
                caseMap['failure'] = {}

            #===========================================================================
            # Because mapKey is the last entry on the row, we must construct some temporary
            # structure to hold the values to be inserted as we read this row before reaching
            # this point. That structure is the 'list'
            #===========================================================================
            if mapKey is not None and mapKey not in caseMap['failure']:
                caseMap['failure'][mapKey] = []
                caseMap['failure'][mapKey].append(0)

            if mapKey is not None:
                caseMap['failure'][mapKey][0] += 1

            #===========================================================================
            # build the temporary list structure keeping track of the key,value pairs
            # encountered in the failure start tag. 
            #
            # typical values include: 
            #       diffFile=filename 
            #       and ???
            #===========================================================================
            if key != 'key':
                attrMap[key] = value

            if self.debug:
                print("\t\t'",key,"'\t\t=>\t\t'",value,"'")

        # multiple rows may be processed and we must combine all values from all rows for this testCase
        if len(caseMap['failure'][mapKey]) == 1:
            # the first time we add this list after the count
            # it is ok for this first list to be empty
            caseMap['failure'][mapKey].append(attrMap)
        else:
            # after the first time we add this list to the list already following the count
            # don't append empty list

            # the key already exists, so just update it
            # but first there might be existing values that we need to append to...
            for existingKey in caseMap['failure'][mapKey][1]:
                if existingKey in attrMap:
                    tempVal = caseMap['failure'][mapKey][1][existingKey] + "," + attrMap[existingKey]
                    attrMap[existingKey] = tempVal
            caseMap['failure'][mapKey][1].update(attrMap)

        return

    ############################################################################
    # Don's version
    #-----------------
    # This is the list of keys that makes the metric tables rows unique
    #   test_run_id, test_level_id, metric_id, test_metric_iteration_no, test_segment_id
    #
    # Because of the structure of Don's data, which repeats all these values and
    # records different failure data. We must detect that and increment the iteration
    # value in order to record that data. The metric table does not update on 
    # duplicate key exception, but assumes a rerun of the same data.
    ############################################################################
    def getIteration(self,propMap,suiteMap, caseMap):
        testName     = propMap["test_nm"]
        suiteName    = suiteMap["name"]
        caseName     = caseMap["name"]

        testLevel = testName+"---"+suiteName+"---"+caseName
        tableKey = testName + '|' + testLevel;

        global uniqKeyMap 
        if tableKey not in uniqKeyMap:
            uniqKeyMap[tableKey] = 0

        uniqKeyMap[tableKey] += 1
        iteration = uniqKeyMap[tableKey]

        return iteration


    ############################################################################
    ############################################################################
    def setAnyCustomAttributesAndReturnErrors(self,cqm,propMap,suiteMap,caseMap):
        # overridable by subclasses with specific needs
        if 'failure' in caseMap:
            if self.verbose:
                print("Record Diff Info with metric List of Pairs",caseMap['failure'])

            # The setMetricCustomAttributeList method expects a list of key,value pairs as in [ [a,b], [c,d] ]
            # thekey must be a simple string but the value should support a json serialized dictionary

            failureMap = caseMap['failure']
            attrList = [['failure',failureMap],]

#            print("JSON ATTR:\n", escapeForJSon(attrList), "\nEND JSON",flush=True)

            cqm.setMetricCustomAttributeList(attrList)

        # By returning None, none of this failure data is inserted into the error
        # handling mechanism, SDS parses this data and build JSON custom attribute
        # data instead.
        return None


############################################################################
# Class Ends Here
############################################################################

############################################################################
# the only immediately executable lines in this file that start the whole
# process
############################################################################
# Launch main - the launch main supplies the parser implementation class
# to avoid having to repeat all the cmd line arg parsing in main, and to 
# allow for easier subclassing implementations
############################################################################
if __name__ == "__main__":
    main(sdstestCQMParser(),sys.argv[1:])

