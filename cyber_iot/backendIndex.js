require('dotenv').config(); 
const bodyParser = require('body-parser');
const express = require("express");
const jwt = require('jsonwebtoken'); 
const fs = require('fs'); 
const crypto = require('crypto'); 
const axios = require('axios'); 
const cors = require('cors'); 
const path = require('path'); 


const PORT = process.env.PORT || 4000; 
const SECRET = process.env.JWT_SECRET
const AI_SERVICE_URL = process.env.AI_URL; 
const LEDGER_FILE = path.join(__dirname, 'ledger.json'); 


const app = express(); 
app.use(bodyParser.json()); 
app.use(cors()); 

// load or inital ledger
let chain = []; 
if(fs.existsSync(LEDGER_FILE)) {
    try {
        chain = JSON.parse(fs.readFileSync(LEDGER_FILE))
    } catch (error) {
        console.error("Failed to parse ledger, starting new one, ", error); 
        chain = []; 
    }
}

function createBlock (prevHash, data) {
    const block = {
        timestamp: new Date().toISOString(), 
        data, 
        prevHash,
    }; 
    block.hash = crypto.createHash('sha256').update(JSON.stringify(block)).digest('hex'); 
    return block; 
}


function addBlock (data) {
    const prevHash = chain.length ? chain[chain.length - 1].hash : '0'; 
    const block = createBlock(prevHash,data);
    chain.push(block);
    fs.writeFileSync(LEDGER_FILE, JSON.stringify(chain, null, 2));
    return block;

}

//--- Simple demo auth
app.post('/auth', (req, res) => {
    const {username} = req.body;
    if (!username) return
    res.status(400).json({error : 'username required'});
    const token = jwt.sign({username}, SECRET , {expiresIn: '4h'});
    res.json({token});

});

function verifyToken (req, res , next ){
    const header = req.headers['authorization'];
    if (!header) return
    res.status(401).json({error: 'missing token'});
    const parts = header.split(' ');
    if (parts.length !== 2) return
    res.status(401).json({error: 'malformed token'});
    const token = parts[1];
    jwt.verify(token, SECRET, (err , decoded) => {
        if (err) return
        res.status(401).json({error: 'invalid token'});
        req.user = decoded;
        next();
    });
}

// endpoints

//health
app.get('/healyth' , (req,res) => res.json({ok : true}));


// freeze Account (called by mobile ot IOT)
app.post('/freezeAccount', verifyToken, async(req, res) => {
    const { device_id, user_id, metadata } = req.body || {}; 
    const event = {
        type: 'freezeAccount',
        device_id: device_id || "unknown", 
        user_id: user_id || "unknown", 
        metadata: metadata || {}, 
        requestedBy: req.user.username
    }; 

    const block = addBlock(event); 
    let aiResult = null; 
    try {
        const resp = await axios.post(AI_SERVICE_URL, {
            user_id, 
        }, {
            timeout: 3000
        });
        aiResult = resp.data; 
        addBlock({type: 'aiCheckResult', user_id, aiResult, by: req.user.username}); 

    } catch (error) {
        console.warn("AI call failed", error.message || error.toString())
    }

    res.json({
        success: true, message: 'Account Frozen', block, aiResult
    });
});

app.post('/getTransactions', verifyToken, (req, res) => {
    const { action, data } = req.body || {}; 
    const block = addBlock({action, data, by: req.user.username});
    res.json({succes: true, block}); 
}); 

app.get('/ledger', verifyToken, (req, res) => {
    res.json({ chain }); 
}); 

app.listen(PORT, () => {
    console.log(`Backend running on http://localhost:${PORT}`)
})