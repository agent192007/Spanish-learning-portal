const axios = require("axios");

async function getWord(word) {
    try {
        const response = await axios.get(
            `https://en.wiktionary.org/api/rest_v1/page/definition/${encodeURIComponent(word)}`,
            {
                headers: {
                    "User-Agent": "SpanishProject/1.0"
                }
            }
        );

        return response.data;
    } catch (err) {
        console.log(err.response?.status);
        console.log(err.response?.data);

        throw err;
    }
}

module.exports = { getWord };