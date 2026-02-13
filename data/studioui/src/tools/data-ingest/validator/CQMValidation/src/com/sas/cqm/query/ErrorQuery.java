package com.sas.cqm.query;

import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicBoolean;

import com.sas.cqm.query.attr.ErrorAttr;
import com.sas.cqm.query.attr.NameAttr;
import com.sas.cqm.query.attr.RunAttr;

//===========================================================================
//===========================================================================
/**
 * @author scwald
 *
 */
//===========================================================================
//===========================================================================
public class ErrorQuery extends AbstractQuery implements Query {

	NameAttr nameAttr = new NameAttr(this);
	RunAttr runAttr = new RunAttr(this);
	ErrorAttr errorAttr = new ErrorAttr(this);

	//===========================================================================
	//===========================================================================
	public ErrorQuery() {
		super("test_run");
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getSelect() {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getSelect(requestColumns ) ;
		runAttr.getSelect(requestColumns ) ;
		errorAttr.getSelect(requestColumns ) ;

		return super.getSelect(requestColumns);
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getGroup(String schema) {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getGroup(requestColumns ) ;
		runAttr.getGroup(requestColumns ) ;
		errorAttr.getGroup(requestColumns ) ;

		return super.getGroup(requestColumns);
		
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getOrder(String schema) {
		ArrayList<String> requestColumns = new ArrayList<>();
		nameAttr.getOrder(requestColumns ) ;
		runAttr.getOrder(requestColumns ) ;
		errorAttr.getOrder(requestColumns ) ;

		return super.getOrder(requestColumns);
	}


	//===========================================================================
	//===========================================================================
	@Override
	public String getFrom(String schema) {
		return super.getFrom(schema);
	}


	//===========================================================================
	//===========================================================================G
	@Override
	public String getFrom(String schema, String alias) {
		String f = super.getFrom(schema, alias);

		f += nameAttr.getFrom(schema, alias);
		f += runAttr.getFrom(schema, alias);
		f += errorAttr.getFrom(schema, alias);
		
		return f;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String getWhere(String schema) {
		AtomicBoolean first = new AtomicBoolean(true);	
		String w = super.getWhere(schema);
		
		String where = "";
		
		where += nameAttr.getWhere(schema, first);
		where += runAttr.getWhere(schema, first);
		where += errorAttr.getWhere(schema, first);
		
		// add other filters

		if ( w != null && w.trim().length() > 0 ) {
			if ( ! first.get() ) {
				where += " AND ";
			}
			where += w ;
		}

		return where;
	}

	//===========================================================================
	//===========================================================================
	@Override
	public String toString() {
		return "Error Query Properties\n========================"
				+nameAttr
				+runAttr
				+errorAttr
				+ "\n";
	}

	//===========================================================================
	// Generated setter/getter below this point
	//===========================================================================
	public void setClassName(String className) { nameAttr.setClassName(className); }
	public void setShowMetricList(boolean value) { nameAttr.setShowMetricList(value); }
	public void setTestRunName(String testRunName) { nameAttr.setTestRunName(testRunName); } 
	public void setTestName(String testName) { nameAttr.setTestName(testName); } 
	public void setTestLevelPath(String testLevelPath) { nameAttr.setTestLevelPath(testLevelPath); } 
	public void setErrorMsg(String errorMsg) { errorAttr.setErrorMsg(errorMsg); } 

}
