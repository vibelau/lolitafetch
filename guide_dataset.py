"""Describe visible tables. Observation dates belong to each table, not the build."""
from datetime import date


def csv_dataset(url, csv_url, name, description, coverage, variables, sources, creator):
    days = [coverage] if isinstance(coverage, str) else coverage
    assert days and all(date.fromisoformat(day).isoformat() == day for day in days)
    assert '#' in url and csv_url.startswith(url.split('#')[0]) and csv_url.endswith('.csv')
    return {
        '@type': 'Dataset', '@id': url, 'url': url,
        'name': name, 'description': description, 'inLanguage': 'en',
        'creator': {'@id': creator['@id']}, 'temporalCoverage': coverage,
        'variableMeasured': variables, 'isBasedOn': list(dict.fromkeys(sources)),
        'distribution': {'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': csv_url},
    }
