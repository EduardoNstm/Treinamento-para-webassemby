function normalizeNames(names) {
    return names.map(name => name.trim().toLowerCase());
}

module.exports = { normalizeNames };
