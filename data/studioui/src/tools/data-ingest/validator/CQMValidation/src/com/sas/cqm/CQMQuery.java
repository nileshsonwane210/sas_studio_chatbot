package com.sas.cqm;

import java.io.PrintStream;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import com.github.cliftonlabs.json_simple.Jsoner;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.sas.cqm.query.DeleteQuery;
import com.sas.cqm.query.ErrorQuery;
import com.sas.cqm.query.MetricQuery;
import com.sas.cqm.query.Query;
import com.sas.cqm.query.TestNameQuery;
import com.sas.cqm.query.TestRunNameQuery;
import com.sas.rpe.cqm.LogAndLogError;

//===========================================================================
// This class acts as a public API for this tool. Except for a few global
// formating options it gets all its attributes from processing the arguments
// passed to the constructor. 
//
//===========================================================================
public class CQMQuery implements LogAndLogError {
	
	static enum QueryState {
		// test_base table only
		TEST,
		TEST_RUN,
		ERROR,
		METRIC,
		DELETE;
	};

	//===========================================================================
	// Gson specific variables
	//===========================================================================
	static final GsonBuilder gsonBuilder = new GsonBuilder();
	static final Gson gsonPretty = gsonBuilder.setPrettyPrinting().create();
	static final Gson gsonStd = new Gson();	
	
	//---------------------------------------------------------------------------
	// Global Options affects all instances
	// package protected so that they can be set by CQMValidate arg parser
	//---------------------------------------------------------------------------
	static boolean verbose 		= false;
	static boolean debug 		= false;
	static boolean doList 		= true;	// prints json list after constructed from query results
	static boolean reportTimes 	= false;

	//---------------------------------------------------------------------------
	// Instance Args
	//---------------------------------------------------------------------------
	final private String dbTableSuffix;
	final private Connection conn;
	final private Query query;

	private QueryState state = QueryState.TEST;
	private int limit = 100;
	private boolean pretty = false;
	private boolean showSql = false;

	//===========================================================================
	// CTOR
	//===========================================================================
	public CQMQuery(String dbSuffix,Connection connection, String argv[]) {

		dbTableSuffix = dbSuffix;
		query = processArgs(argv);
		conn = connection;
	}
	
	//===========================================================================
	//===========================================================================
	public Query getQuery() {
		return query;
	}

	//===========================================================================
	//===========================================================================
	public String getSql(String schema) {
		return query.getSql(schema);
	}

	//===========================================================================
	/*
	 *  FROM JIRA STORY https://rndjira.sas.com/browse/RPEPERF-1119
	 * 
	 *	The goal is to produce a utility tool for verifying that the expected data got 
	 *	into the DB from a CQM test script. Need to explore the command line options and 
	 *	what all needs to be passed but something like the following is a basic first start
	 *	
	 *	The command below indicates that we expect 10 testLevels associated with this test [-print will print them]
	 *
	 *	cqm-expect 10 -testName TEST -testlevels [-print]
	 *
	 *	cqm-expect 10 -testName TEST -metrics
	 *
	 *	Terms that expect could report on are: 
	 *
	 *		testlevels,
	 *		levelErrors,
	 *		runErrors,
	 *		numVUsers,
	 *		customAttributes,
	 *		className,
	 *		metricCount,
	 *		metricNames,
	 *		metricValues
	 *		<all metrics filterable by testlevels and possibly errors, className>
	 *
	 *	If multiple terms are supplied they should be ANDed
	 *
	 *	The idea is to run a test script to generate N data items in CQM DB
	 *
	 *	Then run expect to count or extract the various terms to ensure the expected terms made it to the DB. 
	 *	This would be used in unittest to detect failures and validate CQM code mods.
	 *
	 */
	//===========================================================================
	private Query processArgs(String argv[]) {

		ErrorQuery errorQ   = new ErrorQuery();
		MetricQuery metricQ  = new MetricQuery();
		TestNameQuery testQ  = new TestNameQuery();
		TestRunNameQuery testRunQ = new TestRunNameQuery();
		DeleteQuery deleteQ = new DeleteQuery();
		Map<String,String> metricCustomMap = new HashMap<>();
		Map<String,String> runCustomMap = new HashMap<>();

		int n = argv.length;
		for ( int i = 0; i < n ; i++) {
			String arg = argv[i];
			
			// simple flags
			if ( arg.equals("-p") || arg.equals("-pretty") || arg.equals("-PRETTY") ) {
				pretty = true;
			}
			else if ( arg.equals("-del") || arg.equals("-delete") || arg.equals("-DELETE") ) {
				state = QueryState.DELETE;
			}
			else if ( arg.equals("-e") || arg.equals("-err") || arg.equals("-error") || arg.equals("-errors") || arg.equals("-ERROR") || arg.equals("-ERRORS") ) {
				state = QueryState.ERROR;
			}
			else if ( arg.equals("-s") || arg.equals("-show") || arg.equals("-sql") ) {
				showSql = true;
			}
			else if ( arg.equals("-l") || arg.equals("-list") ) {
				metricQ.setList();
				errorQ.setList();
				testQ.setList();
				testRunQ.setList();
			}
			else if ( arg.equals("-ll") || arg.equals("-levellist") ) {
				testQ.setShowLevelList(true);
				testRunQ.setShowLevelList(true);
			}
			else if ( arg.equals("-ml") || arg.equals("-metriclist") ) {
//				// if already in metric state, 
//				if ( state == QueryState.METRIC ) {
//					continue;
//				}
				//metricQ.setList();
				//errorQ.setList();
				testQ.setShowMetricList(true);
				testRunQ.setShowMetricList(true);
			}
			else if ( arg.equals("-c") || arg.equals("-count") || arg.equals("-Count") || arg.equals("-COUNT") ) {
//				if ( state ==  QueryState.METRIC ) {
//					continue;
//				}
				metricQ.setCount();
				errorQ.setCount();
				testQ.setCount();
				testRunQ.setCount();
			}
			//
			//
			// options with args
			else if ( (arg.equals("-tn") || arg.equals("-test") || arg.equals("-testname") || arg.equals("-testName") || arg.equals("-TESTNAME")) && (i+1) < n ) {
				i++;
				String testName = argv[i];
				deleteQ.setTestName(testName);
				metricQ.setTestName(testName);
				errorQ.setTestName(testName);
				testQ.setTestName(testName);
				testRunQ.setTestName(testName);
			}
			else if (( arg.equals("-tr") || arg.equals("-testrun") || arg.equals("-testrunname") || arg.equals("-testRunName") || arg.equals("-TESTRUNNAME")) && (i+1) < n ) {
				i++;
				String testRunName = argv[i];
				deleteQ.setTestRunName(testRunName);
				metricQ.setTestRunName(testRunName);
				errorQ.setTestRunName(testRunName);
				testRunQ.setTestRunName(testRunName);
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				if ( state !=  QueryState.METRIC && state != QueryState.ERROR ) {
					state = QueryState.TEST_RUN;
				}
			}
			else if (( arg.equals("-tl") || arg.equals("-testlevel") || arg.equals("-testlevelpath") || arg.equals("-testLevel") || arg.equals("-TESTLEVEL")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String testLevelPath = argv[i];
				metricQ.setTestLevelPath(testLevelPath);
				errorQ.setTestLevelPath(testLevelPath);
				testQ.setTestLevelPath(testLevelPath);
				testRunQ.setTestLevelPath(testLevelPath);
			}
			else if (( arg.equals("-mn") || arg.equals("-metric") || arg.equals("-metricname") || arg.equals("-metricName") || arg.equals("-METRICNAME")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String metricName = argv[i];
				metricQ.setMetricName(metricName);
				if ( state !=  QueryState.ERROR ) {
					state = QueryState.METRIC;
				}
			}
			else if (( arg.equals("-mv") || arg.equals("-value") || arg.equals("-metricvalue") || arg.equals("-metricValue") || arg.equals("-METRICVALUE")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String metricValue = argv[i];
				metricQ.setMetricValue(metricValue);
				if ( state !=  QueryState.ERROR ) {
					state = QueryState.METRIC;
				}
			}
			else if (( arg.equals("-vu") || arg.equals("-vuser") || arg.equals("-vuserid") || arg.equals("-vuserId") || arg.equals("-VUSERID")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String vuserId = argv[i];
				metricQ.setSegmentId(vuserId);
				if ( state !=  QueryState.ERROR ) {
					state = QueryState.METRIC;
				}
			}
			else if (( arg.equals("-cn") || arg.equals("-classname") || arg.equals("-className") || arg.equals("-CLASSNAME")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String className = argv[i];
				testQ.setClassName(className);
				testRunQ.setClassName(className);
				metricQ.setClassName(className);
				//errorQ.setClassName(className);	// possible, but a more complex query that I currently support
			}
			else if (( arg.equals("-rc") || arg.equals("-rcust") || arg.equals("-runcustom") || arg.equals("-runCustom")) && (i+2) < n ) {
				i++;
				String key = argv[i];
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String value = argv[i];
				runCustomMap.put(key,value);
				testRunQ.setCustomRunAttr(runCustomMap);
				if ( state != QueryState.METRIC && state != QueryState.ERROR ) {
					state = QueryState.TEST_RUN;
				}
			}
			else if (( arg.equals("-mc") || arg.equals("-mcust") || arg.equals("-metriccustom") || arg.equals("-metricCustom")) && (i+2) < n ) {
				i++;
				String key = argv[i];
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String value = argv[i];
				metricCustomMap.put(key,value);
				metricQ.setCustomMetricAttr(metricCustomMap);
				if ( state !=  QueryState.ERROR ) {
					state = QueryState.METRIC;
				}
			}
			else if (( arg.equals("-em") || arg.equals("-emsg") || arg.equals("-emesg") || arg.equals("-errormsg") || arg.equals("-errorMsg") || arg.equals("-ERRORMSG")) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				String errorMsg = argv[i];
				errorQ.setErrorMsg(errorMsg);
				state = QueryState.ERROR;
			}
			else if ( ( arg.equals("-lim") || arg.equals("-limit") || arg.equals("-Limit") || arg.equals("-LIMIT") ) && (i+1) < n ) {
				i++;
				if ( state ==  QueryState.DELETE ) {
					continue;
				}
				limit = Integer.parseInt(argv[i]);
				metricQ.setLimit(limit);
				errorQ.setLimit(limit);
				testQ.setLimit(limit);
				testRunQ.setLimit(limit);
			}
			else if ( arg.equals("") ) {
				// collapsed argument -ignore it
			}
			else {
				logError("Unrecognized command line arg: '"+arg+"'\nIn full arg list\n"+Arrays.toString(argv));
			}
		}

//System.out.println("Query State "+state);
		
		switch ( state ) {
			case TEST: 		return testQ;
			case TEST_RUN: 	return testRunQ;
			case ERROR: 	return errorQ;
			case METRIC: 	return metricQ;
			case DELETE: 	return deleteQ;
			default:		return metricQ;
		}
	}

	
	//===========================================================================
	// This method accepts a java sql Type integer value and returns a String
	// representation of that type value. Useful primarily in printing human
	// readable messages
	//===========================================================================
	public String typeStr(int t) {
		switch ( t ) {
			case java.sql.Types.BIT:            		return "java.sql.Types.BIT";            
			case java.sql.Types.TINYINT:        		return "java.sql.Types.TINYINT";        
			case java.sql.Types.SMALLINT:       		return "java.sql.Types.SMALLINT";       
			case java.sql.Types.INTEGER:        		return "java.sql.Types.INTEGER";        
			case java.sql.Types.BIGINT:         		return "java.sql.Types.BIGINT";         
			case java.sql.Types.FLOAT:          		return "java.sql.Types.FLOAT";          
			case java.sql.Types.REAL:           		return "java.sql.Types.REAL";           
			case java.sql.Types.DOUBLE:         		return "java.sql.Types.DOUBLE";         
			case java.sql.Types.NUMERIC:        		return "java.sql.Types.NUMERIC";        
			case java.sql.Types.DECIMAL:        		return "java.sql.Types.DECIMAL";        
			case java.sql.Types.CHAR:           		return "java.sql.Types.CHAR";           
			case java.sql.Types.VARCHAR:        		return "java.sql.Types.VARCHAR";        
			case java.sql.Types.LONGVARCHAR:    		return "java.sql.Types.LONGVARCHAR";    
			case java.sql.Types.DATE:           		return "java.sql.Types.DATE";           
			case java.sql.Types.TIME:           		return "java.sql.Types.TIME";           
			case java.sql.Types.TIMESTAMP:      		return "java.sql.Types.TIMESTAMP";      
			case java.sql.Types.BINARY:         		return "java.sql.Types.BINARY";         
			case java.sql.Types.VARBINARY:      		return "java.sql.Types.VARBINARY";      
			case java.sql.Types.LONGVARBINARY:  		return "java.sql.Types.LONGVARBINARY";  
			case java.sql.Types.NULL:           		return "java.sql.Types.NULL";           
			case java.sql.Types.OTHER:          		return "java.sql.Types.OTHER";          
			case java.sql.Types.JAVA_OBJECT:    		return "java.sql.Types.JAVA_OBJECT";        
			case java.sql.Types.DISTINCT:       		return "java.sql.Types.DISTINCT";           
			case java.sql.Types.STRUCT:         		return "java.sql.Types.STRUCT";             
			case java.sql.Types.ARRAY:          		return "java.sql.Types.ARRAY";              
			case java.sql.Types.BLOB:           		return "java.sql.Types.BLOB";               
			case java.sql.Types.CLOB:           		return "java.sql.Types.CLOB";               
			case java.sql.Types.REF:            		return "java.sql.Types.REF";                
			case java.sql.Types.DATALINK: 				return "java.sql.Types.DATALINK";
			case java.sql.Types.BOOLEAN: 				return "java.sql.Types.BOOLEAN";
			case java.sql.Types.ROWID: 					return "java.sql.Types.ROWID";
			case java.sql.Types.NCHAR: 					return "java.sql.Types.NCHAR";
			case java.sql.Types.NVARCHAR: 				return "java.sql.Types.NVARCHAR";
			case java.sql.Types.LONGNVARCHAR: 			return "java.sql.Types.LONGNVARCHAR";
			case java.sql.Types.NCLOB: 				 	return "java.sql.Types.NCLOB";
			case java.sql.Types.SQLXML: 				return "java.sql.Types.SQLXML";
			case java.sql.Types.REF_CURSOR: 			return "java.sql.Types.REF_CURSOR";
			case java.sql.Types.TIME_WITH_TIMEZONE: 	return "java.sql.Types.TIME_WITH_TIMEZONE";
			case java.sql.Types.TIMESTAMP_WITH_TIMEZONE: return "java.sql.Types.TIMESTAMP_WITH_TIMEZONE";
			default: return "--unknown--";
		}
	}

	//===========================================================================
	// This is a generic reader method that will read a single column value and
	// return the result as on Object. It does ignore the SQL Null type and treats
	// it identically to a null value. It currently ignores special type values
	// that we don't use.
	//
	// I made guesses on certain items such as BIT REAL CHAR and various VARCHAR
	// as to which method is used to read those values. These have not been tested
	//===========================================================================
	static public Object readObject(ResultSet rs,int type,int column) throws SQLException {
		Object o = null;
		switch (type) {
			case java.sql.Types.BIT:            		o = rs.getBoolean(column); break; // return "java.sql.Types.BIT";            
			case java.sql.Types.TINYINT:        		o = rs.getByte(column); break; // return "java.sql.Types.TINYINT";        
			case java.sql.Types.SMALLINT:       		o = rs.getShort(column); break; // return "java.sql.Types.SMALLINT";       
			case java.sql.Types.INTEGER:        		o = rs.getInt(column); break; // return "java.sql.Types.INTEGER";        
			case java.sql.Types.BIGINT:         		o = rs.getLong(column); break; // return "java.sql.Types.BIGINT";         
			case java.sql.Types.FLOAT:          		o = rs.getFloat(column); break; // return "java.sql.Types.FLOAT";          
			case java.sql.Types.REAL:           		o = rs.getDouble(column); break; // return "java.sql.Types.REAL";           
			case java.sql.Types.DOUBLE:         		o = rs.getDouble(column); break; // return "java.sql.Types.DOUBLE";         
			case java.sql.Types.NUMERIC:        		o = rs.getDouble(column); break; // return "java.sql.Types.NUMERIC";        
			case java.sql.Types.DECIMAL:        		o = rs.getDouble(column); break; // return "java.sql.Types.DECIMAL";        
			case java.sql.Types.CHAR:           		o = rs.getString(column); break; // return "java.sql.Types.CHAR";           
			case java.sql.Types.VARCHAR:        		o = rs.getString(column); break; // return "java.sql.Types.VARCHAR";        
			case java.sql.Types.LONGVARCHAR:    		o = rs.getString(column); break; // return "java.sql.Types.LONGVARCHAR";    
			case java.sql.Types.DATE:           		o = rs.getDate(column); break; // return "java.sql.Types.DATE";           
			case java.sql.Types.TIME:           		o = rs.getTime(column); break; // return "java.sql.Types.TIME";           
			case java.sql.Types.TIMESTAMP:      		o = rs.getTimestamp(column); break; // return "java.sql.Types.TIMESTAMP";      
			case java.sql.Types.BINARY:         		break; // return "java.sql.Types.BINARY";         
			case java.sql.Types.VARBINARY:      		break; // return "java.sql.Types.VARBINARY";      
			case java.sql.Types.LONGVARBINARY:  		break; // return "java.sql.Types.LONGVARBINARY";  
			case java.sql.Types.NULL:           		o = null; break; // return "java.sql.Types.NULL";           
			case java.sql.Types.OTHER:          		o = rs.getObject(column); break; // JSON // return "java.sql.Types.OTHER";          
			case java.sql.Types.JAVA_OBJECT:    		break; // return "java.sql.Types.JAVA_OBJECT";        
			case java.sql.Types.DISTINCT:       		break; // return "java.sql.Types.DISTINCT";           
			case java.sql.Types.STRUCT:         		break; // return "java.sql.Types.STRUCT";             
			case java.sql.Types.ARRAY:          		break; // return "java.sql.Types.ARRAY";              
			case java.sql.Types.BLOB:           		break; // return "java.sql.Types.BLOB";               
			case java.sql.Types.CLOB:           		break; // return "java.sql.Types.CLOB";               
			case java.sql.Types.REF:            		break; // return "java.sql.Types.REF";                
			case java.sql.Types.DATALINK: 				break; // return "java.sql.Types.DATALINK";
			case java.sql.Types.BOOLEAN: 				o = rs.getBoolean(column); break; // return "java.sql.Types.BOOLEAN";
			case java.sql.Types.ROWID: 					break; // return "java.sql.Types.ROWID";
			case java.sql.Types.NCHAR: 					o = rs.getString(column); break; // return "java.sql.Types.NCHAR";
			case java.sql.Types.NVARCHAR: 				o = rs.getString(column); break; // return "java.sql.Types.NVARCHAR";
			case java.sql.Types.LONGNVARCHAR: 			o = rs.getString(column); break; // return "java.sql.Types.LONGNVARCHAR";
			case java.sql.Types.NCLOB: 				 	break; // return "java.sql.Types.NCLOB";
			case java.sql.Types.SQLXML: 				break; // return "java.sql.Types.SQLXML";
			case java.sql.Types.REF_CURSOR: 			break; // return "java.sql.Types.REF_CURSOR";
			case java.sql.Types.TIME_WITH_TIMEZONE: 	o = rs.getTime(column); break; // return "java.sql.Types.TIME_WITH_TIMEZONE";
			case java.sql.Types.TIMESTAMP_WITH_TIMEZONE: o = rs.getTimestamp(column); break; // return "java.sql.Types.TIMESTAMP_WITH_TIMEZONE";
			default: break; // return "--unknown--";
		}
		return o;
	}

	//===========================================================================
	//===========================================================================
	public boolean isDelete() {
		return getQuery() instanceof DeleteQuery;
	}

	//===========================================================================
	//===========================================================================
	public int run(PrintStream out) {
		if ( isDelete() ) {
			return runDelete(out,(DeleteQuery)getQuery());
		}
		else {
			return runStd(out);
		}
	}

	//===========================================================================
	//===========================================================================
	public int runDelete(PrintStream out, DeleteQuery query) {

		if ( debug ) {
			out.println("Dump Query Command obj\n{\n"+query+"\n}\n");
		}
		
		String schema = "cqm_mart";

		String sqlAll = query.getSql(schema);
		
		String sqlAr[] = sqlAll.split(";");
		int total = 0;
		for (String sql : sqlAr) {
		
		
			if ( verbose || debug || showSql ) {
				out.println("SQL:\n"+sql);
			}
			
			ArrayList<Map<String,Object>> list = new ArrayList<>();
			LinkedHashMap<String,Object> rowMap = new LinkedHashMap<>();
			list.add(rowMap);

			// This try () {} syntax guarantees the ps/rs are closed under all exit conditions
			try ( PreparedStatement ps = conn.prepareStatement(sql) ) {

				if ( ps.execute() ) {
					// has resultSet - which should be no for delete
				}
				else {
					// has count or not 
					int count = ps.getUpdateCount();
					total += count;

					rowMap.put("status", "ok");
					rowMap.put("deleted rows", count);

				}
			}
			catch ( SQLException e ) {
				System.err.println("SQL\n"+sql+"\n");
				e.printStackTrace();

				rowMap.put("status", "fail");
				rowMap.put("error", e.getMessage());
			}

			String json = toJSon(list);
			out.println(json);
		}
				
		return total;
	}
	
	//===========================================================================
	// Each invocation of the constructor, builds and populates the query object
	// from the command line args given. This method, then accesses the query to
	// get the generated SQL and then executes it, printing a JSon representation
	// of the results. This returns the number of rows retrieved. The printing of
	// the JSON is optionally formatted. The caller will get counts by default, 
	// the optional -list will print the JSON containing all the rows retrieved
	// and -pretty will make the JSON human readable.
	//===========================================================================
	public int runStd(PrintStream out) {

		if ( debug ) {
			out.println("Dump Query Command obj\n{\n"+query+"\n}\n");
		}
		
		String schema = "cqm_mart";

		String sql = query.getSql(schema);
		
		if ( verbose || debug || showSql ) {
			System.err.println("SQL:\n"+sql);
		}
		
		ArrayList<Map<String,Object>> list = new ArrayList<>();

		int countRows = 0;

		// This try () {} syntax guarantees the ps/rs are closed under all exit conditions
		try ( PreparedStatement ps = conn.prepareStatement(sql) ) {

			try ( ResultSet rs = ps.executeQuery() ) {
				ResultSetMetaData meta = rs.getMetaData();
				int nCol = meta.getColumnCount();

				if ( debug ) { out.print("Meta N-Columns="+nCol); }

				while ( rs.next() ) {
					countRows++;

					if ( debug ) { out.println("Row: "+countRows); }

					LinkedHashMap<String,Object> rowMap = new LinkedHashMap<>();
					for(int column = 1 ; column <= nCol ; column++) {
						String name = meta.getColumnName(column);
						int type = meta.getColumnType(column);
						Object o = readObject(rs, type, column);
						//+" "+typeStr(type)

						if ( debug ) { out.println(String.format("\t%30s\t%s", name, o != null ? o : "")); }
						
						// only reporting non-null values
						if ( o != null ) {
							if ( o instanceof String ) {
								// Strings must have non-empty values to be reported
								if ( ((String)o).trim().length() > 0 ) {
									rowMap.put(name, o );
								}
							} 
							else {
								// don't convert simple numbers
								if ( !(o instanceof Number) ) {
									o = o.toString(); // convert all dataTypes to String objects for serialize
								}
								// all other types report any value
								rowMap.put(name, o);
							}
						}
					}
					list.add(rowMap);
				}

				//if ( ! debug ) {
					String json = toJSon(list);
					if ( doList ) {
						out.println(json);
					}
					else {
				//		out.println("Count "+countRows+ " Bytes "+json.length());
						if ( json.length() < 100 ) {
							out.println(json);
						}
						else {
							out.println("{ \"More than 100 bytes and -noDoList is specified\" }");
						}
					}
				//}
				//else {
				//	out.println("Count "+countRows);
				//}
			}
		}
		catch ( SQLException e ) {
			System.err.println("SQL\n"+sql+"\n");
			e.printStackTrace();
		}
				
		return countRows;
	}


	//===========================================================================
	// GSON slightly faster than Jsoner
	//===========================================================================
	private String toJSonGson(List<Map<String,Object>> list) {
		
		Gson gson = pretty ? gsonPretty : gsonStd;
			
		long start = System.currentTimeMillis();
		String json = gson.toJson(list);
		long end = System.currentTimeMillis();
		long delta = end-start;
		double elapsed = delta/1e3;
		
		if ( reportTimes ) {
			System.out.println(String.format("\nGSON   %8.3f %d",elapsed,json.length()));
		}

		return json;
	}

	//===========================================================================
	// Jsoner slightly slower than GSON
	//===========================================================================
	private String toJSonJsoner(List<Map<String,Object>> list) {
		
		long start = System.currentTimeMillis();
		String json = Jsoner.serialize(list);
		if ( pretty ) {
			json = Jsoner.prettyPrint(json);
		}
		long end = System.currentTimeMillis();
		long delta = end-start;
		double elapsed = delta/1e3;

		if ( reportTimes ) {
			System.out.println(String.format("Jsoner %8.3f %d",elapsed,json.length()));
		}

		return json;
	}

	//===========================================================================
	// convert result list to json determining which json tool to use here
	//===========================================================================
	private String toJSon(List<Map<String,Object>> list) {
		
		String json = toJSonGson(list);
		if ( reportTimes ) {
			json = toJSonJsoner(list);
		}

		return json;
	}
}
