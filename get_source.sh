#!/bin/bash
set -e

VERSION="1.85.0"
VERSION_UNDERSCORE="${VERSION//./_}"
ARCHIVE="boost_${VERSION_UNDERSCORE}.tar.bz2"
EXTRACTED_DIR="boost_${VERSION_UNDERSCORE}"
DOWNLOAD_URL="https://downloads.sourceforge.net/project/boost/boost/${VERSION}/${ARCHIVE}"

mkdir -p source
cd source

# remove invalid archive
if [ -f "${ARCHIVE}" ]; then
    file_type=$(file -b --mime-type "${ARCHIVE}")
    if [[ "$file_type" != "application/x-bzip2" ]]; then
        echo "⚠️ Removing invalid archive file: ${ARCHIVE}"
        rm -f "${ARCHIVE}"
    fi
fi

# download archive
if [ ! -f "${ARCHIVE}" ]; then
    echo "📥 Downloading Boost ${VERSION} (.tar.bz2)..."
    curl -L -o "${ARCHIVE}" "${DOWNLOAD_URL}"
fi

# verify format
file_type=$(file -b --mime-type "${ARCHIVE}")
if [[ "$file_type" != "application/x-bzip2" ]]; then
    echo "❌ Downloaded file is not a valid bzip2 archive: ${ARCHIVE}"
    exit 1
fi

# extract
if [ -d "${EXTRACTED_DIR}" ]; then
    echo "🧹 Removing previous extracted directory: ${EXTRACTED_DIR}"
    rm -rf "${EXTRACTED_DIR}"
fi

echo "📦 Extracting ${ARCHIVE}..."
tar -xjf "${ARCHIVE}"
echo "✅ Boost ${VERSION} extracted."
