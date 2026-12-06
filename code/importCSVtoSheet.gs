

function importCSVtoSheet() {
  // Define the URL of the CSV file and the Spreadsheet ID
  const csvUrl = 'https://raw.githubusercontent.com/yuval-harpaz/alarms/master/data/oct7database.csv';
  const spreadsheetId = '1OkULZJGPRnQFSr2MkYEPS54bXj9Rr91TEmTnAIRhsJU';

  // Fetch the CSV file (throw on failure so the run is reported as failed)
  const response = UrlFetchApp.fetch(csvUrl, { muteHttpExceptions: true });
  if (response.getResponseCode() !== 200) {
    throw new Error('CSV fetch failed: HTTP ' + response.getResponseCode());
  }

  // Parse the CSV data
  const rows = Utilities.parseCsv(response.getContentText());
  const header = rows[0];
  const linkCol = header.indexOf('הנצחה');
  const nliCol = header.indexOf('הספריה הלאומית');
  if (linkCol < 0) Logger.log("Column 'הנצחה' not found.");
  if (nliCol < 0) Logger.log("Column 'הספריה הלאומית' not found.");
  const esc = s => s.replace(/"/g, '""');

  // Build the hyperlink formulas in memory, so the whole table is written in
  // one call (per-cell setFormula calls exceeded the 6-minute limit)
  for (let i = 1; i < rows.length; i++) {
    if (linkCol >= 0) {
      const v = rows[i][linkCol];
      if (v && v.startsWith('https://www.idf.il/')) {
        rows[i][linkCol] = '=HYPERLINK("' + esc(v) + '")';
      }
    }
    if (nliCol >= 0) {
      const v = rows[i][nliCol];
      // use the CSV string: 18-digit IDs exceed numeric precision
      if (/^\d{18}$/.test(v)) {
        rows[i][nliCol] = '=HYPERLINK("https://www.nli.org.il/he/authorities/' + v + '")';
      }
    }
  }

  // Clear old content (in case the CSV got shorter) and write everything at once
  const sheet = SpreadsheetApp.openById(spreadsheetId).getSheetByName('Table');
  sheet.clearContents();
  sheet.getRange(1, 1, rows.length, header.length).setValues(rows);

  Logger.log('Data imported successfully: ' + (rows.length - 1) + ' rows.');
}
