const uniq = require("lodash/uniq");

function uniqueNames(names) {
    return uniq(names);
}

module.exports = { uniqueNames };
