

function importCSVtoSheet() {
  try {
    // Define the URL of the CSV file and the Spreadsheet ID
    const csvUrl = 'https://raw.githubusercontent.com/yuval-harpaz/alarms/master/data/oct7database.csv';
    const spreadsheetId = '1OkULZJGPRnQFSr2MkYEPS54bXj9Rr91TEmTnAIRhsJU';

    // Fetch the CSV file
    const response = UrlFetchApp.fetch(csvUrl);
    const csvData = response.getContentText();

    // Parse the CSV data
    const rows = Utilities.parseCsv(csvData);

    // Convert Col22 to string
    for (let i = 1; i < rows.length; i++) {
      if (rows[i][21]) { // Col22 is the 22nd column, index 21
        rows[i][21] = String(rows[i][21]);
      }
    }

    // Open the Spreadsheet and the target sheet
    const sheet = SpreadsheetApp.openById(spreadsheetId).getSheetByName('Table');


    // Paste the CSV data into the sheet
    // sheet.getRange(2, 1, rows.length - 1, rows[0].length).setValues(rows.slice(1));
    sheet.getRange(1, 1, rows.length , rows[0].length).setValues(rows);

    Logger.log('Data imported successfully.');
  } catch (error) {
    Logger.log('Error: ' + error.toString());
  }
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("Table");
  var data = sheet.getDataRange().getValues();
  var columnName = "הנצחה"; // The name of the column
  var headerRow = data[0];
  var columnIndex = headerRow.indexOf(columnName) + 1; // Find the index of the "הנצחה" column
  if (columnIndex > 0) {
    for (var i = 1; i < data.length; i++) { // Start from the second row to skip the header
      var cellValue = data[i][columnIndex - 1]; // Get the value of the cell in the "הנצחה" column
      if (cellValue && typeof cellValue === 'string' && cellValue.startsWith("https://www.idf.il/")) {
        // Encode the URL and set it as a hyperlink
        var encodedUrl = encodeURI(cellValue);
        sheet.getRange(i + 1, columnIndex).setFormula('=HYPERLINK("' + cellValue + '")');
      }
    }
  } else {
    Logger.log("Column 'הנצחה' not found.");
  }
  var columnName = "הספריה הלאומית"; // The name of the column
  var columnIndex = headerRow.indexOf(columnName) + 1; // Find the index of the "הנצחה" column
  if (columnIndex > 0) {
    for (var i = 1; i < data.length; i++) { // Start from the second row to skip the header
      var cellValue = data[i][columnIndex - 1]; // Get the value of the cell in the "הנצחה" column
      if (!isNaN(cellValue) && cellValue.toString().length === 18 && Number(cellValue) > 10000) {
        // Encode the URL and set it as a hyperlink
        var encodedUrl = encodeURI(cellValue);
        sheet.getRange(i + 1, columnIndex).setFormula('=HYPERLINK("https://www.nli.org.il/he/authorities/' + cellValue + '")');
      }
    }
  } else {
    Logger.log("Column 'הספריה הלאומית' not found.");
  }

}
