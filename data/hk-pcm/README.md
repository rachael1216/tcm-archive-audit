# Hong Kong pCm archive (English)

Source: Hong Kong Department of Health and the Chinese Medicine Council of Hong Kong, *List of applications for proprietary Chinese medicine (pCm) registration*, provided through DATA.GOV.HK. Intellectual-property rights remain with the Government and the relevant organisations. The local study used unmodified records compressed as gzip. This repository contains only counts of within-identifier equality patterns. The four XML files are available from the official archive. Their uncompressed bytes are verified against the SHA-256 values below. [Dataset record](https://data.gov.hk/en-data/dataset/hk-dh-cmd-cmd-list-of-proprietary-chinese-medicine) · [English XML resource](https://data.gov.hk/en-data/dataset/hk-dh-cmd-cmd-list-of-proprietary-chinese-medicine/resource/d9a02315-8f19-4085-ba3b-eee6b6ecc02e) · [Open data terms](https://data.gov.hk/en/terms-and-conditions)

The archive API lists timestamped versions for the publisher's resource URL. We chose the last archive timestamp in each of 2020, 2022, 2024 and 2026, with the search cut off on 2026-12-09 (UTC+8). This date-selection rule was fixed before computing the change counts. The XML `revisedDate` agrees with each archive date. [Official archive API specification](https://data.gov.hk/en/help/api-spec)

| Archive timestamp (UTC+8) | Total XML product rows | HKC rows used | SHA-256 of uncompressed XML |
| --- | ---: | ---: | --- |
| 20201231-1118 | 8,253 | 2,668 | `de90455d05b7c77a75a6e54b01a4a96ec7bac8ae1df7364dace9f3e18ede91a7` |
| 20221230-1036 | 8,095 | 4,278 | `61bec9ea982d1156da9afe60830921f4611729a8f383c17b3550b102f34facae` |
| 20241231-1023 | 8,195 | 6,001 | `0e23c2f23f3f6f364b5e79cab1c4939ad3053085b777a463a5ebb75ad62c8879` |
| 20261130-1055 | 8,398 | 8,398 | `77dbff6f8bdbf172f4a06e799ba00197ff0b4d6eed8cb4603c001da7c1aba420` |

The appended timestamp in each filename can be passed unchanged to the following download query. Access to the live archive is needed only to retrieve these originals again.

```sh
curl -fsSL -G 'https://app.data.gov.hk/v1/historical-archive/get-file' \
  --data-urlencode 'url=https://www.cmchk.org.hk/datagovhk/psistore/pcm/list_of_pcm_en.xml' \
  --data 'time=20201231-1118' -o 20201231-1118.xml
```

The analysis uses only `pcmNo` and `regHolderApplicant` on XML `contents/pcm` entries. It excludes IDs outside the exact HKC format and preserves unobserved dates as missing. Counts across years can reflect the number of records carrying an HKC identifier. Differing normalized strings are observed labels, with no inference about current registration holders, legal entity identity, or clinical facts.

Patterns use a hyphen for absence and consecutive digits for labels in order of first observation. A label has no meaning outside its own identifier. To audit the table, obtain the XML files, compress each to the timestamp followed by .xml.gz and run `python registry.py --raw DIRECTORY`. No download is required for the pair experiment.
