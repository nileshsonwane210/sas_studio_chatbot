package com.sas.cqm;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileReader;
import java.io.IOException;
import java.io.PrintStream;
import java.net.MalformedURLException;
import java.net.URISyntaxException;
import java.net.URL;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.sql.Connection;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import com.sas.cqm.query.Query;
import com.sas.rpe.cqm.CQMProperties;
import com.sas.rpe.cqm.CQMProperties.CQMInternalProperties;
import com.sas.rpe.cqm.LogAndLogError;
import com.sas.rpe.cqm.db.DBUtil;

//===========================================================================
//===========================================================================
public class CQMValidate implements LogAndLogError {
	//---------------------------------------------------------------------------
	// Global App Args
	//---------------------------------------------------------------------------
	static private String  dbSuffix 	= "prod";
	static private String  cmdFile 	    = null;

	static private HashSet<Integer> doSet = null;	// if defined which test numbers to run
	// map contains a connection for each of the 3 systems (dev,test,prod) that we support
	// this should make it possible to to fetch results from different source systems at 
	// runtime in the same process
	static private final HashMap<String,Connection> connMap = new HashMap<>();

	private final CQMQuery cqmQuery;
	private final Connection dbConnection;

	//===========================================================================
	// This constructor is for the test class that reads the command line args
	// and should not be considered a public API. That is CQMQuery.
	//===========================================================================

	public CQMValidate(Connection connection,String argv[]) {

		dbConnection = connection;
		cqmQuery = new CQMQuery(dbSuffix,connection,argv);
	}

	//===========================================================================
	// for use with CmdFile
	//===========================================================================
	public CQMValidate(Connection connection) {

		cqmQuery = null;
		dbConnection = connection;
	}

	//===========================================================================
	//
	// Filters
	// Either testName or testRun is required. 
	// 
	// -testName: In the case of just testName the results will be for all
	//			  	derived test runs in aggregation
	//				SELECT ... FROM ... WHERE test_base.test_nm LIKE '%{testNameValue}%'
	//
	// -testRun: In the case of testRun, testName is not needed and the results
	//				will be for data specific to that testRun
	//				SELECT ... FROM ... WHERE test_run.test_run_nm LIKE '%{testRunNameValue}%'
	//
	// -testLevel: This can be applied to either testName or testRun 
	//				with testName: SELECT ... FROM ... WHERE test_base.test_nm LIKE '%{testNameValue}%' 
	//													AND  test_level.test_level_path_txt LIKE '%{testlevelValue}%'
	//
	//				with testRun: SELECT ... FROM ... WHERE test_run.test_run_nm LIKE '%{testRunNameValue}%'
	//													AND  test_level.test_level_path_txt LIKE '%{testlevelValue}%'
	//
	// there are three categories
	//	1) general - (testName, testRun, testLevel)
	//		all of these filters operate and scope the more specific ones below
	//
	// 	2) error related
	//		filter by specific error message (partial specification allowed)
	//		
	// 	3) metric related
	//		filter metrics by className
	//		filter metrics by metricName
	//		filter metrics by metricValue
	//		filter metrics by VuserId
	//
	// -list shows all matching rows
	//===========================================================================
	static private void help(String msg, String helpOption) {
		String cmd = "cqmValidate";
		
		helpOption = helpOption.toLowerCase();

		if ( msg != null && msg.length() > 0 ) {
			System.out.println(msg);
		}
		System.out.println("USAGE: "+cmd+" [-h|elp] [-v|erbose] [-deb|ug] [-del|ete] [-error] [-p|retty] [-cmdFile file] [-{option} {optionArg} ...]");
		System.out.println("");
		System.out.println("The default action is to return the count of the matching criteria. However, the -list ");
		System.out.println("option will cause the results set to be printed in JSon format, the -pretty option will");
		System.out.println("convert that JSon to a human readable format.");
		System.out.println("All string filters accept '%' in the string for partial matches using LIKE syntax.");
		System.out.println("");
		System.out.println("At a minimum -testName or -testRunName are required. The following command line options");
		System.out.println("are shown in isolation for documentation purposes but may be combined for additional filtering.");
		System.out.println("\nNon-Query Options");
		System.out.println("\t: "+cmd+" [-s|how             ] - show generated SQL - [aka -sql]");
		System.out.println("\t: "+cmd+" [-h|elp             ] '-h' => short help, '-help' => long help with examples");
		System.out.println("\t: "+cmd+" [-deb|ug            ]            ");
		System.out.println("\t: "+cmd+" [-v|erbose          ]            ");
		System.out.println("\t: "+cmd+" [-report|times      ] - will print execution time of query to stdout");
		System.out.println("\t: "+cmd+" [-db {prod|test|dev}] - [prod] ");	// actually the schema name suffix

		System.out.println("\nGeneric Options:");
		System.out.println("\t: "+cmd+" [-lim|it {NumRows}  ] - limits number of output rows printed [default 10]");
		System.out.println("\t: "+cmd+" [-count             ] - [default] ");	// report back count not list format [default]
		System.out.println("\t: "+cmd+" [-l|ist             ] - json list format");
		System.out.println("\t: "+cmd+" [-p|retty           ] - formats output in human readable form ");


		System.out.println("\nSpecial modes");
		System.out.println("\t: "+cmd+" [-cmd|File          ]  contains a file of CQMValidate cmds that will be executed in batch");
		System.out.println("\t: "+cmd+" [-del|ete           ]  -delete mode ");
		System.out.println("\t: "+cmd+" [-e|rr|or           ]  -error mode - report on error statistics");

		// filter by these
		System.out.println("\nTest Name and Test Run Name Filter Options");
		System.out.println("\t: "+cmd+" [-test|name {testName}       ] aka -tn");
		System.out.println("\t: "+cmd+" [-testrun|name {testRun}     ] aka -tr ");
		System.out.println("\t: "+cmd+" [-testlevel|path {testLevel} ] aka -tl");
		System.out.println("\t: "+cmd+" [-metriclist                 ] aka -ml, for use with testName and testRunName queries only");	// list all metrics assoc with
		System.out.println("\t: "+cmd+" [-levellist                  ] aka -ll, for use with testName and testRunName queries only");	// list all testlevels assoc with
		System.out.println("\t: "+cmd+" [-runcustom {attribute}      ] aka -rcust or -rc ");
		
		// metric filter data
		System.out.println("\nMetric Filter Options");
		System.out.println("\t: "+cmd+" [-classname {className}      ] aka -cn");
		System.out.println("\t: "+cmd+" [-metric|name {metricName}   ] aka -mn");
		System.out.println("\t: "+cmd+" [-metricvalue {metricValue}  ] aka -value or -mv ");
		System.out.println("\t: "+cmd+" [-vuserid {VuserId}          ] aka -vu");
		System.out.println("\t: "+cmd+" [-metriccustom {attribute}   ] aka -mcust or -mc ");

		System.out.println("\nError Filter Options");
		// error data
		System.out.println("\t: "+cmd+" -error [-errormsg {runErrorMsg} ] aka -emsg ");


		System.out.println("\nDELETE Options");
		System.out.println("\t: "+cmd+" -delete [-testname {testName}] aka -tn - all testRuns must be deleted first");
		System.out.println("\t: "+cmd+" -delete [-testrun {testRun}  ] aka -tr - deletes 1 or more test runs");
		System.out.println("\t: "+cmd+" -cmdFile filename - runs each command in file 1 line at at time");


		// if fully spelled out, not just -h, show more examples
		if ( helpOption.equals("-help") || helpOption.equals("--help") ) {
			System.out.println("\nExamples");
			dumpExamples(cmd);
		}

	}

	//===========================================================================
	// This process from the command line only arguments that a related to the
	// class as a whole and not the instance specifics.
	// things such as verbose, debug and db (to connect to)
	//===========================================================================
	private static String[] getAppArgs(String argv[]) {

		// where binary command (BASH) or Jar is located
		File runFrom = urlToFile(getLocation(CQMValidate.class));
		String s0 = runFrom != null ? runFrom.getParent() : ".";
		String s1 = runFrom != null && runFrom.getParentFile() != null ? runFrom.getParentFile().getParent() : ".";
		
		// Where user executed command from, CWD
		//String currentDir = System.getProperty("user.dir");
		Path currentRelativePath = Paths.get("");
		String s2 = currentRelativePath.toAbsolutePath().toString();
		String s3 = currentRelativePath.toAbsolutePath().getParent().toString();
		
		String baseDir = null;
		String checkDirs[] = { s0, s1, s2, s3 };
		for ( String dir : checkDirs ) {
			File f = new File(dir,"conf");
			if ( f.exists() ) {
				baseDir = f.getParentFile().getAbsolutePath();
				break;
			}
		}
		
		if ( baseDir == null ) {
			System.err.println("Unable to find config dir using the following directories\n" + Arrays.toString(checkDirs));
			System.exit(1);
		}

//System.out.println("Exiting prop = "+prop+"\nRun from "+runFrom);
//System.exit(0);

		ArrayList<String> passOn = new ArrayList<>();
		int n = argv.length;
		for ( int i = 0; i < n ; i++) {
			String arg = argv[i];
			
			// simple flags
			if ( arg.equals("-h") || arg.equals("-help") || arg.equals("--help") || arg.equals("-HELP") ) {
				help("",arg);
				System.exit(0);
			}
			else if ( arg.equals("-v") || arg.equals("-verbose") || arg.equals("-VERBOSE") ) {
				CQMQuery.verbose = true;
			}
			else if ( arg.equals("-deb") || arg.equals("-debug") || arg.equals("-DEBUG") ) {
				CQMQuery.debug = true;
			}
			else if ( arg.equals("-nodolist") || arg.equals("-nodoList") || arg.equals("-NODOLIST") ) {
				// suppresses print out of a json list after it is constructed from query results
				CQMQuery.doList = false;
			}
			else if ( arg.equals("-report") || arg.equals("-reporttimes") || arg.equals("-reportTimes") || arg.equals("-REPORTTIMES") ) {
				CQMQuery.reportTimes = true;
			}
			//
			// options with args
			else if ( (arg.equals("-conf") || arg.equals("-confDir") || arg.equals("-CONFDIR")) && (i+1) < n ) {
				i++;
				baseDir = argv[i];
			}
			else if ( (arg.equals("-db") || arg.equals("-Db") || arg.equals("-DB")) && (i+1) < n ) {
				i++;
				dbSuffix = argv[i];
			}
			else if ( (arg.equals("-cmdFile") || arg.equals("-cmd") || arg.equals("-cmdfile")) && (i+1) < n ) {
				i++;
				cmdFile = argv[i];
			}
			else if ( (arg.equals("-testset") || arg.equals("-testSet") || arg.equals("-TESTSET")) && (i+1) < n ) {
				i++;
				String set = argv[i];
				String parts[] = set.split(",");
				doSet = new HashSet<Integer>();
				for ( String part : parts ) {
					doSet.add(Integer.valueOf(part));
				}
			}
			else {
				passOn.add(arg);
			}
		}
		
		// Use CQMProperties to load each of the 3 properties files and establish connection objects to each
		// to save in the connMap

		String opt[] = {"dev", "test", "prod" };
		for ( String suffix : opt ) {
			// only connect to 1 db, which was indicated on the cmd line
			if ( ! suffix.equals(dbSuffix)) {
				continue;
			}
			// try with conf subdir first
			String propFile = baseDir+"/conf/metric-"+suffix+".properties";
			String prop = "-properties="+propFile;

			// then try without conf subdir if the above does not exist
			if ( ! new File(propFile).exists() ) {
				propFile = baseDir+"/metric-"+suffix+".properties";
				prop = "-properties="+propFile;
			}

			CQMInternalProperties cqmProp;
			String cqmArgv[] = { prop, "-logDir", "NO_LOGS", "-db", dbSuffix};	// the logDir flag is needed to trigger the ignore log redirection

			// reset the once flag to allow reloading and defining a copy for each of the property files
			CQMProperties.once.set(false);
			CQMProperties.initialize(cqmArgv, null);

			cqmProp = CQMProperties.getProperties();
			
			if ( CQMQuery.debug || CQMQuery.verbose ) {
				System.out.println(cqmProp);
			}

			try {
				// because we are creating 3 connections to different sources, defeat the cache by clearing it
				if ( cqmProp.verbose || cqmProp.debug ) {
					System.out.println("DB Connecting to "+suffix+" prop file="+prop);
				}
				// no retry logic here intentionally
				// this method throws when any db related exception is raised
				Connection conn = DBUtil.getPostgresConnection(cqmProp).getConnection();
				connMap.put(suffix, conn);
				// only connect to 1 db, which was indicated on the cmd line
				break;
			}
			catch ( SQLException e ) {
				throw new RuntimeException("Unable to establish connection to DB, unexpected error encountered. Program exiting... Please check the logs.",e);
			}
		}

		return passOn.toArray(new String[passOn.size()]);
	}

	//===========================================================================
	// This main entry point which may run as a single comand or execute the
	// main unitTest driver
	//===========================================================================
	public static void main(String[] args) {
		
		// AppArgs are removed from the returned arg list
		String passOnArgs[] = getAppArgs(args);

		if ( passOnArgs.length > 0 && passOnArgs[0].equalsIgnoreCase("-unittest")) {
			unitTest();
		}
		else {
			ByteArrayOutputStream baos = new ByteArrayOutputStream();
			PrintStream out = new PrintStream(baos);

			if ( cmdFile != null ) {
				new CQMValidate(connMap.get(dbSuffix)).runCmdFile(out);
			}
			else {
				new CQMValidate(connMap.get(dbSuffix),passOnArgs).run(out);
			}
			System.out.println(baos.toString());
		}
	}

	//===========================================================================
	//===========================================================================
	// From a testName perspective here are the things you can filter on.
	//		-tn testName
	//		-tl testLevels created by any testRun derived from this testName
	//		-cn className  created by any testRun derived from this testName
	//		-ec error count associated with any testRun derived from this testName
	//
	// From a testRun perspective here are the things you can filter on.
	//		-tr testRunName
	//		-tl testLevels created by any testRun derived from this testRunName
	//		-cn className  created by any testRun derived from this testRunName
	//		-mn metricName  created by any testRun derived from this testRunName
	//		-ec error count associated with any testRun derived from this testRunName
	//
	// From a testRun perspective here are the things you can filter on.
	// -em "error message"
	//===========================================================================
	//===========================================================================
	private static String[][] unitTestName() {
		String testName1 = "%chandrenUItest%";
		String testName2 = "%SASTransformServices_p1_TestSuite%";
		String testName3 = "%spockTestValidate%";
		String className = "com.sas.dataflow.representations.flows.OutputPortReferenceSpec";

		String argSet[][] = {
				// 1-Index, Expected Result Count, args... 

				// testName1
				{ "1", "1", "-tn", testName1, },
				{ "2", "1", "-tn", testName1, "-pretty", },
				{ "3", "1", "-tn", testName1, "-list", },
				{ "4", "1", "-tn", testName1, "-list", "-pretty", },

				// testName2
				{ "5", "1", "-tn", testName2, },
				{ "6", "1", "-tn", testName2, "-pretty", },
				{ "7", "1", "-tn", testName2, "-list", },
				{ "8", "1", "-tn", testName2, "-list", "-pretty", },

				{ "9", "1", "-tn", testName2, "-tl", "%author%", },
				{ "10", "6", "-tn", testName2, "-tl", "%author%", "-list", "-limit", "100", },
				{ "11", "6", "-tn", testName2, "-tl", "%author%", "-list", "-pretty", "-limit", "100", },
				{ "12", "1", "-tn", testName2, "-ml", },
				{ "13", "7", "-tn", testName2, "-ml", "-list", },
				{ "14", "7", "-tn", testName2, "-ml", "-list", "-pretty", },

				{ "15", "1", "-tn", testName3, "-cn", className, },
				{ "16", "1", "-tn", testName3, "-cn", className, "-list", },
				{ "17", "1", "-tn", testName3, "-cn", className, "-list", "-pretty", },

				{ "18", "1", "-tn", testName3, "-cn", "%", },
				{ "19", "10", "-tn", testName3, "-cn", "%", "-list", "-limit", "10", },
				{ "20", "10", "-tn", testName3, "-cn", "%", "-list", "-pretty", "-limit", "10", },

				{ "21", "1", "-tn", testName1, "-tr", testName1 },
				{ "22", "2", "-tn", testName1, "-tr", testName1, "-list", "-limit", "3" },
				{ "23", "2", "-tn", testName1, "-tr", testName1, "-list", "-pretty", "-limit", "3" },

				/// TESTING TEST-LEVEL reporting
				{ "24",   "1", "-tn", testName1, "-levellist", }, 
				{ "25",   "1", "-tn", testName1, "-levellist", }, 
				{ "26",   "2", "-tn", testName1, "-levellist", "-list", "-limit", "3"}, 
				{ "27",   "2", "-tn", testName1, "-levellist", "-list", "-pretty", "-limit", "2"}, 
		};
		
		return argSet;
	}

	//===========================================================================
	//===========================================================================
	private static String[][] unitTestRunName() {
		// testName 1 has only 2 test runs
		String runName1  = "%chandrenUItest%";
		String testPath1 = "chandrenUItest|dataManagement_datexp_import";
		String className1 = "dataManagement_datexp_import";

		// testName 2 has more than 1378 test runs
		String testName2 = "%SASTransformServices_p1_TestSuite%";
		String runName2  = "%SASTransformServices_p1_TestSuite-2021%";	// all runs from this year 
		String runName3  = "%csvParser%";	
	
		String runName4  = "%spockTestValidate%";
		String className4 = "com.sas.dataflow.representations.flows.OutputPortReferenceSpec";
		String testPath4="spockTestValidate|com.sas.dataflow.representations.flows.OutputPortReferenceSpec";


		String argSet[][] = {

				// 1-Index, Expected Result Count, args... 
				{ "1",  "1", "-tr", runName1, },
				{ "2",  "1", "-tr", runName1, "-pretty", },
				{ "3", "2", "-tr", runName1, "-list", },
				{ "4", "2", "-tr", runName1, "-list", "-pretty" },

				// use the testname as a filter which will match all runs of that test
				{ "5",  "1", "-tr", testName2, },
				{ "6",  "1", "-tr", testName2, "-pretty", },
				{ "7", "10", "-tr", testName2, "-list", "-limit", "10", },					// there are 1378 to choose from
				{ "8", "2", "-tr", testName2, "-list", "-pretty", "-limit", "2",  },		// there are 1378 to choose from

				{  "9",  "1", "-tr", runName2, },
				{ "10",  "1", "-tr", runName2, "-pretty", },
				{ "11", "10", "-tr", runName2, "-list", "-limit", "10", },					// there are 514 matches
				{ "12", "2", "-tr", runName2, "-list", "-pretty", "-limit", "2", },		// there are 514 matches

				// Filter on runName1
				{ "13",  "1", "-tr", runName1, "-tl", testPath1, "-cn", className1, }, 
				{ "14", "2", "-tr", runName1, "-tl", testPath1, "-cn", className1, "-list", }, 
				{ "15", "2", "-tr", runName1, "-tl", testPath1, "-cn", className1, "-list", "-pretty", }, 

				// Filter on runName2
				{ "16", "1", "-tr", runName4, "-tl", testPath4, "-cn", className4, }, 
				{ "17", "1", "-tr", runName4, "-tl", testPath4, "-cn", className4, "-list", }, 
				{ "18", "1", "-tr", runName4, "-tl", testPath4, "-cn", className4, "-list", "-pretty", }, 

				// Filter on runName3 and custom attr
				{ "19", "1", "-tr", runName3, "-rcust", "willtrace", "%" }, 
				{ "20", "4", "-tr", runName3, "-rcust", "willtrace", "%", "-list", }, 
				{ "21", "2", "-tr", runName3, "-rcust", "willtrace", "%", "-list", "-pretty", "-limit", "2" }, 

				// test name and run together
				{ "22", "1", "-tr", runName1, "-tn", runName1 },
				{ "23", "2", "-tr", runName1,  "-tn", runName1, "-list", "-limit", "3"},
				{ "24", "2", "-tr", runName1,  "-tn", runName1, "-list", "-pretty", "-limit", "3" },

				/// TESTING TEST-LEVEL reporting
				{ "25",   "1", "-tr", runName1, "-levellist", }, 
				{ "26",   "1", "-tr", runName1, "-levellist", }, 
				{ "27",   "3", "-tr", runName1, "-levellist", "-list", "-limit", "3"}, 
				{ "28",   "2", "-tr", runName1, "-levellist", "-list", "-pretty", "-limit", "2"}, 
				
				/// TESTING A Failed case, shown query returns 0, but same query in SQLWorkbench works fine
				/// This test only works in the -db prod on command line context
				{ "29", "1", "-testrun", "sas-studio-app_2021-04-%", "-count",  "-limit", "999999", },
					

		};
		
		return argSet;
	}
		

	//===========================================================================
	// Group of Unit tests involving the Metric based data
	//===========================================================================
	private static String[][] unitTestMetrics() {
		// testName 1 has only 2 test runs
		String runName1  = "%chandrenUItest%";
		String testPath1 = "chandrenUItest|dataManagement_datexp_import";
		String className1 = "dataManagement_datexp_import";

		// matching level and class and run
		String runName4  = "%spockTestValidate%";
		String className4 = "com.sas.dataflow.representations.flows.OutputPortReferenceSpec";
		String testPath4a="spockTestValidate|com.sas.dataflow.representations.flows.OutputPortReferenceSpec";
		String testPath4b="spockTestValidate|com.sas.dataflow.representations.flows.OutputPortReferenceSpec|Test equals";

		String argSet[][] = {

				// Filter on runName1
				{ "1",  "1", "-tr", runName1, "-tl", testPath1, "-cn", className1, "-mn", "Elapsed Time", }, 
				{ "2", "2", "-tr", runName1, "-tl", testPath1, "-cn", className1, "-mn", "Elapsed Time", "-list", }, 
				{ "3", "2", "-tr", runName1, "-tl", testPath1, "-cn", className1, "-mn", "Elapsed Time", "-list", "-pretty", "-limit", "2"}, 

				// Filter on runName1
				{ "4", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", }, 
				{ "5", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", "-list", }, 
				{ "6", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", "-list", "-pretty", "-limit", "2"}, 
				{ "7", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Total Errors", }, 
				{ "8", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Elapsed Time", "-list", }, 
				{ "9", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Elapsed Time", "-list", "-pretty", "-limit", "2"}, 
				{ "10", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Total Failures", }, 
				{ "11", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Total Failures", "-list", }, 
				{ "12", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Total Failures", "-list", "-pretty", "-limit", "2"}, 
				{ "13", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Total Tests Skipped", }, 
				{ "14", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Elapsed Time", "-list", }, 
				{ "15", "1", "-tr", runName4, "-tl", testPath4b, "-cn", className4, "-mn", "Elapsed Time", "-list", "-pretty", "-limit", "2"}, 
				{ "16", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", }, 
				{ "17", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", "-list", }, 
				{ "18", "1", "-tr", runName4, "-tl", testPath4a, "-cn", className4, "-mn", "Elapsed Time", "-list", "-pretty", "-limit", "2"}, 
				
				// special cases where metric name is not a filter
				{ "19", "15", "-tr", "AdvCqmHelperBashExample.202102221419", "-metric", "Description", 		"-list", "-limit", "15", "-pretty" },
				{ "20", "12", "-tr", "AdvCqmHelperBashExample.202102221419", "-metric", "Transaction Rate", "-list", "-limit", "15", "-pretty" },
				{ "21", "13", "-tr", "AdvCqmHelperBashExample.202102221419", "-metric", "Elapsed Time", 	"-list", "-limit", "15", "-pretty" },
		};
		
		return argSet;
	}
		
	//===========================================================================
	// Group of Unit Tests for the Error based metrics
	//
	//		@TODO this is incomplete
	//
	//===========================================================================
	private static String[][] unitTestError() {
		String testNameError = "%Parser%";
		String runNameError  = "%Parser%";	
		String testPath2Error = "%Designer%";
		String runNameError2 = "AdvCqmHelperBashExample.202102231628";

		String argSet[][] = {
				// 1-Index, Expected Result Count, args... 
				{ "1",   "1", "-error", "-tn", testNameError, "-count", }, 
				{ "2",   "1", "-error", "-tr", runNameError,  "-count", }, 
				{ "3",   "1", "-error", "-tr", runNameError, "-tl", testPath2Error, "-count", }, 

				{ "4",   "3", "-error", "-tr", runNameError, "-tl", testPath2Error, "-list", "-limit", "3"  }, 
				{ "5",   "2", "-error", "-tr", runNameError, "-tl", testPath2Error, "-list", "-pretty", "-limit", "2" }, 

				{ "6",   "1", "-error", "-tr", runNameError, "-tl", testPath2Error, "-emsg", "%happened%", "-count",}, 
				{ "7",   "3", "-error", "-tr", runNameError, "-tl", testPath2Error, "-emsg", "%happened%", "-list",  "-limit", "3" }, 
				{ "8",   "2", "-error", "-tr", runNameError, "-tl", testPath2Error, "-emsg", "%happened%", "-list", "-pretty", "-limit", "2" }, 

				{ "9",   "0", "-error", "-tr", "badtime-2021-01-26_1322" , "-emsg", "%anything%", "-list", "-pretty", "-limit", "2" }, 

				
				{ "10",  "0", "-error", "-tr", runNameError2, "-list", "-limit", "30"  }, 
				{ "11",  "0", "-error", "-tr", runNameError2, "-list", "-pretty", "-limit", "20" }, 
		};
		
		return argSet;
	}

	//===========================================================================
	//===========================================================================
	private static String[][] unitTestDelete() {
//		String testNameToDelete  = "DeleteMe";	
		String runNameToDelete  = "DeleteMe%";	

		String argSet[][] = {
				// only legal if no test runs exist -no wild cards accepted
//				{ "1", "111", "-delete", "-tn", testNameToDelete, }, 

				// 1-Index, Expected Result Count, args... 
				{ "1", "1", "-delete", "-tr", runNameToDelete, }, 
				{ "2", "1", "-delete", "-tr", runNameToDelete, }, 			// need more than 1 test to prevent group number incr
				{ "3", "1", "-delete", "-tr", runNameToDelete, "-pretty"},
				

				// these produce the proper exceptions
//				{ "3", "111", "-delete", "-tn", "%", }, 	// illegal should throw
//				{ "4", "111", "-delete", "-tn", "%%", }, 	// illegal should throw
//				{ "5", "111", "-delete", "-tn", "%A%", }, 	// illegal should throw
//
//				{ "6", "111", "-delete", "-tr", "%", }, 	// illegal should throw
//				{ "7", "111", "-delete", "-tr", "%%", }, 	// illegal should throw
//				{ "8", "111", "-delete", "-tr", "%A%", }, 	// illegal should throw
				

		};
		
		return argSet;
	}

	//===========================================================================
	//
	//===========================================================================
	private static void dumpExamples(String cmd) {
		String all[][][] = {
				unitTestName(),
				unitTestRunName(),
				unitTestMetrics(),
				unitTestError(),
				unitTestDelete(),
		};
		for ( String argSet[][] : all ) {
			for ( String a[] : argSet ) {
				
				if ( a != null && a.length > 2 ) {
					// remove first two numbers from the argSet
					//int testNum = Integer.valueOf(a[0]);
					//int expect  = Integer.valueOf(a[1]);
				
					String args[] = new String[a.length-2];
					// copy skipping the testNum and expect columns
					System.arraycopy(a, 2, args, 0, args.length);
					StringBuilder strbuf = new StringBuilder();
					strbuf.append(" ");
					for (String s: args) {
						strbuf.append(s).append(" ");
					}
					String s = strbuf.toString();
					System.out.println(cmd+s);
				}
			}
		}
	}

	//===========================================================================
	// A simple unit test driver that instantiates multiple copies of this program
	// each with a different set of command line args.
	//===========================================================================
	private static void unitTest() {

		String all[][][] = {
				new String[][] { {"Group #1 TestName"}, },
				unitTestName(),
				new String[][] { {"Group #2 TestRunName"}, },
				unitTestRunName(),
				new String[][] { {"Group #3 TestMetrics"}, },
				unitTestMetrics(),
				new String[][] { {"Group #4 TestErrors"}, },
				unitTestError(),
				new String[][] { {"Group #5 Delete"}, },
				unitTestDelete(),
		};

		int pass = 0;
		int fail = 0;
		ArrayList<String> failedTests = new ArrayList<>();

		int group = 0;
		for ( String argSet[][] : all ) {
			int num = 0;
			if ( argSet.length == 1 ) {
				group++;
				System.out.println();
				System.out.println("#################################################################");
				System.out.println("#################################################################");
				System.out.println("### Group "+group+" Test "+argSet[0][0]);
				System.out.println("#################################################################");
				System.out.println("#################################################################");
				System.out.println();
			}
			else {
				for ( String a[] : argSet ) {
					num++;
					
					if ( a != null && a.length > 2 ) {
						int testNum = Integer.valueOf(a[0]);
						int expect  = Integer.valueOf(a[1]);
						if ( testNum != num ) {
							System.err.println("Group "+group+" TestIndex "+testNum+"does not match internal count "+num+"");
						}
					
						// if the testSet arg was specified, use it to only run the chosen tests
						if ( doSet != null ) {
							if ( ! doSet.contains(num) ) {
								continue;
							}
						}
						
						String args[] = new String[a.length-2];
						// copy skipping the testNum and expect columns
						System.arraycopy(a, 2, args, 0, args.length);
						
						try {
							CQMValidate test = new CQMValidate(connMap.get(dbSuffix),args);

							System.out.println();
							System.out.println("#######################################################");
							System.out.println("### Group "+group+" Test #"+num+" with args "+Arrays.toString(args));
							System.out.println("### Query "+test.getQuery().getClass().getSimpleName());
							ByteArrayOutputStream baos = new ByteArrayOutputStream();
							PrintStream out = new PrintStream(baos);
							
							// if the DeleteQuery, use its definition of run to perform the delete
							int result = test.run(out);
							if ( expect >= 0 ) {
								System.out.println("### "+expect+" expected rows.");
								System.out.println("### "+result+" rows returned.");
								if ( expect != result ) {
									System.out.println("Results did not match expected, The SQL was\n"+test.getSql("cqm_mart"));
									fail++;
									failedTests.add("FailedTest: Group "+group+" Index "+num+" "+test.getQuery().getClass().getSimpleName()+" "+expect+" != "+result);
								}
								else {
									pass++;
								}
							}
							else {
								System.out.println("### "+result+" rows returned.");
								pass++;
							}
							System.out.println("#######################################################");
							System.out.println(baos.toString());
						}
						catch ( RuntimeException e ) {
							e.printStackTrace();
						}
					}
				}
			}
		};
		System.out.println("Pass "+pass);
		System.out.println("Fail "+fail);
		for(String s: failedTests) {
			System.out.println(s);
		}
	}

	//===========================================================================
	//===========================================================================
	int runCmdFile(PrintStream out) {
		int total = 0;

		File f = new File(cmdFile);

		if ( CQMQuery.verbose || CQMQuery.debug ) {
			System.out.println("Run CmdFile "+cmdFile);
		}
		

		try ( FileReader r = new FileReader(f) ) {

			BufferedReader br = new BufferedReader(r);
			String line = "";
			while ( (line = br.readLine()) != null ) {
				List<String> list = new ArrayList<String>();
				Matcher m = Pattern.compile("([^\"]\\S*|\".+?\")\\s*").matcher(line);
				while (m.find())
					//list.add(m.group(1)); // Add .replace("\"", "") to remove surrounding quotes.
					list.add(m.group(1).replace("\"", "")); //  to remove surrounding quotes.
				
				String argv[] = list.toArray(new String[list.size()]);

				if ( CQMQuery.verbose || CQMQuery.debug ) {
					System.out.println("Cmd: line "+line);
					System.out.println("Cmd: argv "+Arrays.toString(argv));
				}
				CQMQuery cqmQuery = new CQMQuery(dbSuffix,dbConnection,argv);
				total += cqmQuery.run(out);
			}
		} 
		catch (FileNotFoundException e) {
			e.printStackTrace();
		} 
		catch (IOException e) {
			e.printStackTrace();
		}

		System.out.println("Total rows deleted "+total);

		return total;
	}

	//===========================================================================
	//===========================================================================
	int run(PrintStream out) {
		return cqmQuery.run(out);
	}

	//===========================================================================
	//===========================================================================
	Query getQuery() {
		return cqmQuery.getQuery();
	}

	//===========================================================================
	//===========================================================================
	String getSql(String schema) {
		return cqmQuery.getSql(schema);
	}

	//===========================================================================
	/**
	 * Gets the base location of the given class.
	 * <p>
	 * If the class is directly on the file system (e.g.,
	 * "/path/to/my/package/MyClass.class") then it will return the base directory
	 * (e.g., "file:/path/to").
	 * </p>
	 * <p>
	 * If the class is within a JAR file (e.g.,
	 * "/path/to/my-jar.jar!/my/package/MyClass.class") then it will return the
	 * path to the JAR (e.g., "file:/path/to/my-jar.jar").
	 * </p>
	 *
	 * @param c The class whose location is desired.
	 * @see FileUtils#urlToFile(URL) to convert the result to a {@link File}.
	 */
	//===========================================================================
	public static URL getLocation(final Class<?> c) {
	    if (c == null) return null; // could not load the class

	    // try the easy way first
	    try {
	        final URL codeSourceLocation =
	            c.getProtectionDomain().getCodeSource().getLocation();
	        if (codeSourceLocation != null) return codeSourceLocation;
	    }
	    catch (final SecurityException e) {
	        // NB: Cannot access protection domain.
	    }
	    catch (final NullPointerException e) {
	        // NB: Protection domain or code source is null.
	    }

	    // NB: The easy way failed, so we try the hard way. We ask for the class
	    // itself as a resource, then strip the class's path from the URL string,
	    // leaving the base path.

	    // get the class's raw resource path
	    final URL classResource = c.getResource(c.getSimpleName() + ".class");
	    if (classResource == null) return null; // cannot find class resource

	    final String url = classResource.toString();
	    final String suffix = c.getCanonicalName().replace('.', '/') + ".class";
	    if (!url.endsWith(suffix)) return null; // weird URL

	    // strip the class's path from the URL string
	    final String base = url.substring(0, url.length() - suffix.length());

	    String path = base;

	    // remove the "jar:" prefix and "!/" suffix, if present
	    if (path.startsWith("jar:")) path = path.substring(4, path.length() - 2);

	    try {
	        return new URL(path);
	    }
	    catch (final MalformedURLException e) {
	        e.printStackTrace();
	        return null;
	    }
	} 

	//===========================================================================
	/**
	 * Converts the given {@link URL} to its corresponding {@link File}.
	 * <p>
	 * This method is similar to calling {@code new File(url.toURI())} except that
	 * it also handles "jar:file:" URLs, returning the path to the JAR file.
	 * </p>
	 * 
	 * @param url The URL to convert.
	 * @return A file path suitable for use with e.g. {@link FileInputStream}
	 * @throws IllegalArgumentException if the URL does not correspond to a file.
	 */
	//===========================================================================
	public static File urlToFile(final URL url) {
	    return url == null ? null : urlToFile(url.toString());
	}

	//===========================================================================
	/**
	 * Converts the given URL string to its corresponding {@link File}.
	 * 
	 * @param url The URL to convert.
	 * @return A file path suitable for use with e.g. {@link FileInputStream}
	 * @throws IllegalArgumentException if the URL does not correspond to a file.
	 */
	//===========================================================================
	public static File urlToFile(final String url) {
	    String path = url;
	    if (path.startsWith("jar:")) {
	        // remove "jar:" prefix and "!/" suffix
	        final int index = path.indexOf("!/");
	        path = path.substring(4, index);
	    }
	    try {
	        //if (PlatformUtils.isWindows() && path.matches("file:[A-Za-z]:.*")) {
	        if (System.getProperty("os.name").startsWith("Windows") && path.matches("file:[A-Za-z]:.*")) {
	            path = "file:/" + path.substring(5);
	        }
	        return new File(new URL(path).toURI());
	    }
	    catch (final MalformedURLException e) {
	        // NB: URL is not completely well-formed.
	    }
	    catch (final URISyntaxException e) {
	        // NB: URL is not completely well-formed.
	    }
	    if (path.startsWith("file:")) {
	        // pass through the URL as-is, minus "file:" prefix
	        path = path.substring(5);
	        return new File(path);
	    }
	    throw new IllegalArgumentException("Invalid URL: " + url);
	}	

	//===========================================================================
	//===========================================================================
	public static String getOsName() {
		return System.getProperty("os.name"); 
	}

	//===========================================================================
	//===========================================================================
	public static boolean isWindows() {
		return getOsName().startsWith("Windows");
	}

}
