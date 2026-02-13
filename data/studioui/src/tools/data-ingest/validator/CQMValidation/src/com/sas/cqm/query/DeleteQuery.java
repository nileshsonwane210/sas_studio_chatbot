package com.sas.cqm.query;

import com.sas.cqm.query.attr.NameAttr;

public class DeleteQuery extends AbstractQuery implements Query {

	private NameAttr nameAttr = new NameAttr(this);

	//===========================================================================
	//===========================================================================
	public DeleteQuery() {
		super("test_run");
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getSql(String schema) {

		String testName    = validateTestName("testName",  nameAttr.getTestName()); 
		String testRunName = validateTestRun("testRunName",nameAttr.getTestRunName()); 

		//---------------------------
		// These are tables associated with TEST_NAME and are not deleted
		//---------------------------
		// test_level
		// test_base
		
		//---------------------------
		// These are tables associated with TEST_RUN_NAME and ARE deleted
		//---------------------------
		// test_level_error
		// test_run_error
		// test_metric
		// test_container_metric_summary
		// test_run
		String op = (nameAttr.testRunName != null && nameAttr.testRunName.contains("%")) ? "LIKE" : "=";

		String testIdList = 
				testRunName != null && testRunName.trim().length() > 0 
					? "SELECT test_run_id FROM "+schema+".test_run WHERE test_run.test_run_nm "+op+" '"+testRunName+"'"
					: "SELECT test_run_id FROM "+schema+".test_run WHERE test_run.test_nm "    +op+" '"+testName+"'";
		
//		String sql = "DELETE FROM "+schema+".test_run WHERE test_run_id IN (" + testIdList +")";
		

		String sql = "DELETE FROM "+schema+".test_run WHERE test_run_id IN (\n" + testIdList + "\n)\n";


//		System.out.println("SQL: "+sql);
		
		return sql;
	}

	//===========================================================================
	//===========================================================================
	private String validateTestName(String fieldName, String value) { 

		if ( value == null ) {
			return value;
		}
		// stricter 
		if ( value.contains("%") ) {
			throw new RuntimeException("The testName ("+value+") may not contain '%' character, "
				+"that matches too many testName's in the DB.");
		}
		return validateTestRun("testName",value);
	}
	
	//===========================================================================
	//
	//===========================================================================
	private String validateTestRun(String fieldName, String value) { 
	
		if ( value == null ) {
			return value;
		}
		if ( value == "%" ) {
			throw new RuntimeException("The "+fieldName+" may not be '%', that matches every "+fieldName+" in the DB.");
		}
		if ( value == "%%" ) {
			throw new RuntimeException("The "+fieldName+" may not be '%%', that matches every "+fieldName+" in the DB.");
		}
		int percentCount = 0;
		int charCount = 0;
		int n = value.length();
		for ( int i = 0; i < n ; i++ ) {
			char c = value.charAt(i);
			if ( c == '%' ) {
				percentCount++;
			}
			else {
				charCount++;
			}
		}
		
		// number of non-percent chars > number of percent chars.
		if ( charCount <= percentCount ) {
			throw new RuntimeException("The "+fieldName+" ("+value+") must have "
				+"more non '%' characters("+charCount+") than '%' characters("+percentCount+"), "
				+"that matches too many "+fieldName+"'s in the DB.");
		}
		return value;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "Delete Query Properties\n========================"
				+nameAttr
//				+runAttr
				+ "\n";
	}
	
	//===========================================================================
	// Since the delete query is destructive, we want the tests for these 
	// fields to be more restrictive, ie can't delete where testName LIKE '%'
	// which is everything.
	//===========================================================================
	public void setTestName(String testName) { 


		nameAttr.setTestName(testName); 
	}

	//===========================================================================
	// Since the delete query is destructive, we want the tests for these 
	// fields to be more restrictive, ie can't delete where testRunName LIKE '%'
	// which is everything.
	//===========================================================================
	public void setTestRunName(String testRunName) { 
		nameAttr.setTestRunName(testRunName); 
	}

}