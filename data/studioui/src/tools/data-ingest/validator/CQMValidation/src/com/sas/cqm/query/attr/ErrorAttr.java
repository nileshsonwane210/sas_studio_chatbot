package com.sas.cqm.query.attr;

import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.AbstractQuery;

public class ErrorAttr {

	public static final String ERROR_MSG 	 = "test_run_error.error_message_txt";
	
	//-------------------------------------------------------
	// ways you can filter a test_run query using test_run table attributes
	//-------------------------------------------------------
	private String errorMsg;

	private AbstractQuery query;

	//===========================================================================
	//===========================================================================
	public ErrorAttr(AbstractQuery q) {
		query = q;
	}

	//===========================================================================
	//===========================================================================
	public void addAllColumn(ArrayList<String> requestColumns) {

		// there are no additional columns
		//requestColumns.add("errorX.x");
	}

	//===========================================================================
	//===========================================================================
	public void conditionalGetColumns(ArrayList<String> requestColumns ) {

		// default - always show these
		requestColumns.add(ERROR_MSG); 

		addAllColumn(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	public void getSelect(ArrayList<String> requestColumns ) {
		
		conditionalGetColumns(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	public void getGroup(ArrayList<String> requestColumns ) {

		conditionalGetColumns(requestColumns);
	}
		
	//===========================================================================
	//===========================================================================
	public void getOrder(ArrayList<String> requestColumns ) {

		conditionalGetColumns(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	public String getFrom(String schema, String alias) {
		String f = "";

//		if ( errorMsg != null && errorMsg.trim().length() > 0 ) {
			f += "\n\tLEFT JOIN   "+schema+".test_level_error ON  test_run.test_run_id = test_level_error.test_run_id";
			f += "\n\tLEFT JOIN   "+schema+".test_run_error   ON  test_run.test_run_id = test_run_error.test_run_id";
//		}
		
		return f;
	}

	//===========================================================================
	//===========================================================================
	public String getWhere(String schema, AtomicBoolean first) {
		String where = "";

		if ( errorMsg != null && errorMsg.trim().length() > 0 ) {
			//where += query.addFI(schema, "error_id", "test_run_error", "error_message_txt", errorMsg, first);
			where += query.addF("test_run_error", "error_message_txt", errorMsg, first, "ErrorAttr");
		}

		if ( ! first.get() ) {
			where += "\n\tAND ";
		}
		first.set(false);
		where += "LENGTH(test_run_error.error_message_txt) != 0 ";
		
		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "TestRunName Query Properties\n========================"
				+AbstractQuery.add("errorMsg",errorMsg)
				+ "\n";
				//+AbstractQuery.add("testUnitName",testUnitName)
	}


	//===========================================================================
	// Generated setter/getter below this point
	//===========================================================================
	public String getErrorMsg() { return errorMsg; } 
	public void setErrorMsg(String errorMsg) { this.errorMsg = errorMsg; } 

	

}
