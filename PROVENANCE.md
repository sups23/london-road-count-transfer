# Data provenance

Use the Department for Transport [raw-count API](https://roadtraffic.dft.gov.uk/api-documentation). The [regions endpoint](https://roadtraffic.dft.gov.uk/api/regions) identifies London as region 6, ONS E12000007. The pilot selects 2017. Each input row reports an hourly count at a site on the survey date, by direction. British National Grid easting and northing are in metres.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Credit UK Department for Transport on derived public outputs. The live API can be revised. The pilot checksum identifies our canonical extract of selected fields.

The full analysis repeats the API query for 2018 and 2019. Each year's manifest under `sources/` records its own retrieval time, row count and canonical extract digest. The download checks these digests on every reproduction, including cached inputs. A future revision to the live API could prevent reproducing the exact extract without an existing verified copy.
