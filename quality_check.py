# quality_check.py - FINAL ACCURATE VERSION
import nltk
import language_tool_python

nltk.download('punkt', quiet=True)

# Initialize LanguageTool
tool = language_tool_python.LanguageTool('en-US')

# ================= COMPREHENSIVE WHITELIST ================= #
# These terms will NEVER be flagged as errors
WHITELIST = {
    # Threat Actors & Groups
    'shinyhunters', 'shiny hunters', 'apt41', 'apt28', 'apt29', 'apt32', 
    'apt33', 'apt34', 'apt35', 'apt37', 'apt38', 'apt40', 'lazarus', 
    'cozy bear', 'fancy bear', 'winnti', 'axiom', 'barium', 'equation group',
    'panda', 'kitten', 'tiger', 'dragon', 'lotus', 'blossom', 'chrysanthemum',
    'cobalt group', 'ta505', 'evil corp', 'wizard spider', 'grim spider',
    'carbon spider', 'dragonfly', 'energetic bear', 'sandworm', 'voodoo bear',
    'bear', 'panda', 'kitten', 'tiger', 'dragon', 'lotus', 'blossom',
    
    # Companies & Organizations (from your essays)
    'pixlr', 'bigbasket', 'mathway', 'unacademy', 'meetmindful', 'tokopedia',
    'wattpad', 'bonobos', 'air india', 'airindia', 'sita', 'group-ib',
    'fireeye', 'mandiant', 'intel 471', 'risk based security', 'at&t',
    'verizon', 'microsoft', 'github', 'amazon', 'aws', 'google', 'ibm',
    'symantec', 'kaspersky', 'trend micro', 'palo alto', 'fortinet',
    'checkpoint', 'mcafee', 'sophos', 'eset', 'bitdefender', 'crowdstrike',
    'sentinelone', 'rapid7', 'offensive security', 'hackthebox', 'tryhackme',
    'star alliance', 'passenger service system', 'pss', 'frequent flyer',
    
    # Tools & Malware
    'mimikatz', 'hashdump', 'cobalt strike', 'badpotato', 'ntlm', 'kerberos',
    'metasploit', 'burp suite', 'wireshark', 'nmap', 'sqlmap', 'nikto',
    'dirb', 'gobuster', 'wfuzz', 'hashcat', 'john', 'hydra', 'bloodhound',
    'crackmapexec', 'impacket', 'responder', 'volatility', 'autopsy', 'ftk',
    'encase', 'x-ways', 'redline', 'yara', 'snort', 'suricata', 'zeek',
    'ossec', 'osquery', 'splunk', 'elasticsearch', 'kibana', 'logstash',
    'maltego', 'recon-ng', 'shodan', 'censys', 'zoomeye', 'fofa', 'virustotal',
    'any.run', 'joe sandbox', 'cuckoo', 'ghidra', 'ida pro', 'radare2',
    'ollydbg', 'x64dbg', 'windbg', 'gdb', 'lldb', 'strace', 'ltrace',
    'tcpdump', 'netcat', 'ncat', 'socat', 'openssl', 'gnupg', 'pgp',
    
    # Technical Terms
    'ransomware', 'malware', 'spyware', 'adware', 'trojan', 'worm', 'virus',
    'backdoor', 'rootkit', 'keylogger', 'botnet', 'implant', 'dropper',
    'downloader', 'loader', 'bootkit', 'firmware', 'wiper', 'cryptolocker',
    'emotet', 'trickbot', 'qakbot', 'zeus', 'dyre', 'gozi', 'ryuk', 'conti',
    'lockbit', 'revil', 'darkside', 'wannacry', 'notpetya', 'petya', 'crysis',
    'phishing', 'spearphishing', 'vishing', 'smishing', 'pharming', 'pretexting',
    'baiting', 'tailgating', 'piggybacking', 'exfiltration', 'lateral movement',
    'persistence', 'privilege escalation', 'command and control', 'c2', 'cnc',
    'beacon', 'payload', 'exploit', 'vulnerability', 'breach', 'incident',
    'threat', 'actor', 'ioc', 'indicator', 'compromise', 'ttp', 'tactic',
    'technique', 'procedure', 'mitre', 'att&ck', 'kill chain', 'diamond model',
    'pyramid of pain', 'underground', 'spree', 'notorious', 'avatar',
    'motivation', 'operating', 'collective', 'moniker', 'forums', 'raid',
    'zero day', 'zeroday', 'ddos', 'dos', 'distributed denial of service',
    'sql injection', 'sqli', 'xss', 'csrf', 'ssrf', 'xxe', 'lfi', 'rfi',
    'path traversal', 'directory traversal', 'buffer overflow', 'heap overflow',
    'stack overflow', 'use after free', 'double free', 'null pointer',
    'race condition', 'toctou', 'symlink attack', 'hardlink attack',
    'clickjacking', 'ui redressing', 'mime sniffing', 'session hijacking',
    'session fixation', 'cookie theft', 'cookie poisoning', 'parameter tampering',
    'form tampering', 'url tampering', 'http smuggling', 'http splitting',
    'http parameter pollution', 'hpp', 'oauth', 'openid', 'saml', 'jwt',
    'api', 'rest', 'graphql', 'soap', 'rpc', 'grpc', 'websocket', 'mqtt',
    'amqp', 'stomp', 'xmpp', 'sip', 'rtp', 'rtsp', 'h.323', 'mgcp',
    'encryption', 'decryption', 'hashing', 'salting', 'peppering', 'aes',
    'rsa', 'ecc', 'ecdsa', 'eddsa', 'sha256', 'sha512', 'sha384', 'sha1',
    'md5', 'blake2', 'blake3', 'argon2', 'bcrypt', 'scrypt', 'pbkdf2',
    'hkdf', 'hmac', 'cmac', 'gmac', 'gcm', 'ccm', 'ctr', 'cbc', 'ecb',
    'ofb', 'cfb', 'xts', 'lrw', 'chacha20', 'poly1305', 'salsa20', 'twofish',
    'blowfish', 'serpent', 'cast5', 'idea', 'rc4', 'rc5', 'rc6', 'des',
    '3des', 'tdes', 'skipjack', 'clipper', 'kaput', 'camellia', 'seed',
    'aria', 'lea', 'speck', 'simon', 'sm2', 'sm3', 'sm4', 'gost', 'magma',
    'kuznyechik', 'streebog', 'grøstl', 'jh', 'keccak', 'skein', 'whirlpool',
    'ripemd', 'tiger', 'haval', 'panama', 'radiogatún', 'fugue', 'shavite',
    'simd', 'echo', 'luffa', 'cubehash', 'mceliece', 'ntruencrypt', 'code-based',
    'lattice-based', 'hash-based', 'multivariate', 'isogeny-based', 'post-quantum',
    'quantum-resistant', 'quantum key distribution', 'qkd', 'bb84', 'e91', 'b92',
    'six-state', 'coherent one-way', 'cow', 'differential phase shift', 'dps',
    'measurement-device-independent', 'mdi-qkd', 'twin-field', 'tf-qkd',
    'satellite qkd', 'micius', 'quess', 'euroqci', 'ukqn', 'openqkd', 'qnet',
    'quantum internet', 'quantum network', 'quantum repeater', 'quantum memory',
    'quantum teleportation', 'quantum entanglement', 'bell state', 'epr pair',
    'quantum cryptography', 'quantum computing', 'qubit', 'quantum gate',
    'quantum circuit', 'quantum algorithm', 'shor', 'grover', 'vqe', 'qaoa',
    'qml', 'quantum machine learning', 'nisq', 'noisy intermediate-scale quantum',
    'quantum supremacy', 'quantum advantage', 'fault-tolerant', 'error correction',
    'surface code', 'toric code', 'color code', 'stabilizer', 'clifford', 't gate',
    'magic state', 'state injection', 'distillation', 'braiding', 'anyon',
    'topological', 'majorana', 'fermion', 'boson', 'photon', 'ion trap',
    'superconducting', 'transmon', 'fluxonium', 'phase qubit', 'charge qubit',
    'spin qubit', 'nv center', 'silicon vacancy', 'quantum dot', 'photonic',
    'linear optical', 'boson sampling', 'gaussian boson sampling', 'continuous variable',
    'discrete variable', 'hybrid quantum', 'quantum-classical', 'variational',
    'ansatz', 'parameterized', 'gradient descent', 'natural gradient',
    'quantum natural gradient', 'fisher information', 'quantum fisher',
    'quantum metrology', 'quantum sensing', 'quantum imaging', 'quantum radar',
    'quantum lidar', 'quantum illumination', 'ghost imaging', 'computational ghost',
    'correlated photon', 'spontaneous parametric down-conversion', 'spdc',
    'four-wave mixing', 'fwm', 'cross-phase modulation', 'xpm', 'self-phase modulation',
    'spm', 'stimulated raman', 'srs', 'stimulated brillouin', 'sbs', 'kerr effect',
    'pockels effect', 'faraday effect', 'magneto-optic', 'electro-optic', 'acousto-optic',
    'nonlinear optics', 'second harmonic', 'shg', 'third harmonic', 'thg', 'sum frequency',
    'sfg', 'difference frequency', 'dfg', 'optical parametric', 'opa', 'opo',
    'frequency comb', 'mode-locked', 'q-switched', 'gain-switched', 'seeded',
    'unseeded', 'amplified', 'regenerative amplifier', 'multi-pass amplifier',
    'chirped pulse', 'cpa', 'opcpa', 'ti:sapphire', 'yb:fiber', 'er:fiber',
    'tm:fiber', 'ho:fiber', 'nd:yag', 'nd:yvo4', 'cr:forsterite', 'cr:lisaf',
    'cr:licaf', 'alexandrite', 'ruby', 'emerald', 'sapphire', 'yag', 'yvo4',
    'gdvo4', 'luvo4', 'kgw', 'kyw', 'bbo', 'lbo', 'ktp', 'kta', 'rtp', 'ppktp',
    'ppln', 'ppslt', 'op-gaas', 'op-gap', 'zngep2', 'aggas2', 'aggase2', 'cdsip2',
    'bagal4se7', 'ligas2', 'ligase2', 'liins2', 'liinse2', 'agins2', 'aginse2',
    'cuins2', 'cuinse2', 'cugas2', 'cugase2', 'znsip2', 'zngep2', 'cdsip2',
    'mgga2s4', 'mgga2se4', 'znga2s4', 'znga2se4', 'cdga2s4', 'cdga2se4',
    'hgga2s4', 'hgga2se4', 'mnga2s4', 'mnga2se4', 'fega2s4', 'fega2se4',
    'coga2s4', 'coga2se4', 'niga2s4', 'niga2se4',
    
    # Protocols & Standards
    'http', 'https', 'tls', 'ssl', 'dns', 'dhcp', 'smtp', 'imap', 'pop3',
    'snmp', 'ntp', 'tcp', 'udp', 'icmp', 'arp', 'ospf', 'bgp', 'mpls', 'vlan',
    'vxlan', 'sdn', 'firewall', 'ids', 'ips', 'waf', 'proxy', 'reverse',
    'forward', 'socks', 'tor', 'i2p', 'freenet', 'onion', 'routing', 'vpn',
    'pptp', 'l2tp', 'ipsec', 'openvpn', 'wireguard', 'ikev2', 'sstp', 'rdp',
    'ssh', 'telnet', 'ftp', 'sftp', 'ftps', 'ldap', 'ldaps', 'kerberos',
    'smb', 'cifs', 'rpc', 'dcom', 'wmi', 'winrm', 'netbios', 'vnc',
    
    # Authentication & Identity
    'authentication', 'authorization', 'accounting', 'aaa', 'mfa', '2fa',
    'totp', 'hotp', 'otp', 'u2f', 'fido', 'sso', 'pam', 'radius', 'tacacs',
    'ntlmv2', 'lm', 'hash', 'pass', 'overpass', 'golden ticket', 'silver ticket',
    'dcsync', 'sync', 'sekurlsa', 'tickets', 'credentials', 'password',
    'passphrase', 'pin', 'biometric', 'fingerprint', 'facial recognition',
    'iris scan', 'retina scan', 'voice recognition', 'behavioral biometric',
    
    # Operating Systems
    'windows', 'linux', 'macos', 'unix', 'bsd', 'freebsd', 'openbsd', 'netbsd',
    'ubuntu', 'debian', 'centos', 'rhel', 'fedora', 'arch', 'gentoo', 'alpine',
    'kali', 'parrot', 'backbox', 'blackarch', 'archstrike', 'active directory',
    'domain', 'controller', 'forest', 'tree', 'ou', 'gpo', 'gpedit', 'regedit',
    'cmd', 'bash', 'zsh', 'fish', 'sh', 'csh', 'ksh', 'tcsh', 'wsl', 'cygwin',
    'msys', 'mingw', 'powershell', 'command prompt', 'terminal', 'console',
    
    # Cloud & Infrastructure
    'cloud', 'oracle', 'digitalocean', 'linode', 'vultr', 'hetzner', 'ovh',
    'rackspace', 'vmware', 'virtualization', 'hypervisor', 'esxi', 'vcenter',
    'vsphere', 'xen', 'kvm', 'qemu', 'virtualbox', 'docker', 'container',
    'kubernetes', 'k8s', 'openshift', 'swarm', 'mesos', 'nomad', 'terraform',
    'ansible', 'puppet', 'chef', 'saltstack', 'jenkins', 'gitlab', 'bitbucket',
    'circleci', 'travis', 'devops', 'ci', 'cd', 'cicd', 'infrastructure as code',
    'iac', 'configuration management', 'orchestration', 'automation', 'pipeline',
    
    # Databases
    'sql', 'nosql', 'mysql', 'postgresql', 'mariadb', 'oracle', 'database',
    'db', 'mongodb', 'couchdb', 'redis', 'memcached', 'cassandra', 'dynamodb',
    'dynamo', 'cosmos', 'neo4j', 'arangodb', 'orientdb', 'influxdb', 'solr',
    'lucene', 'hadoop', 'hdfs', 'hive', 'spark', 'kafka', 'rabbitmq', 'activemq',
    'zeromq', 'nanomsg', 'mqtt', 'amqp', 'stomp', 'couchbase', 'riak', 'voltadb',
    'aerospike', 'hazelcast', 'ignite', 'gemfire', 'coherence', 'tangosol',
    
    # Programming Languages
    'python', 'javascript', 'typescript', 'java', 'csharp', 'c++', 'cpp', 'c',
    'go', 'golang', 'rust', 'ruby', 'perl', 'php', 'swift', 'kotlin', 'scala',
    'haskell', 'erlang', 'elixir', 'clojure', 'f#', 'vb', 'vbscript', 'lua',
    'r', 'julia', 'dart', 'flutter', 'react', 'angular', 'vue', 'svelte', 'node',
    'js', 'django', 'flask', 'fastapi', 'spring', 'laravel', 'rails', 'express',
    'asp', 'net', 'core', 'mvc', 'webapi', 'wcf', 'wpf', 'winforms', 'uwp',
    
    # File Extensions
    'exe', 'dll', 'sys', 'drv', 'ocx', 'ax', 'tlb', 'olb', 'res', 'ico', 'cur',
    'bmp', 'gif', 'jpg', 'jpeg', 'png', 'svg', 'webp', 'avif', 'heic', 'heif',
    'raw', 'cr2', 'nef', 'arw', 'dng', 'psd', 'ai', 'eps', 'pdf', 'xps', 'oxps',
    'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'odt', 'ods', 'odp', 'rtf',
    'txt', 'md', 'markdown', 'tex', 'latex', 'html', 'htm', 'xhtml', 'xml',
    'json', 'yaml', 'yml', 'toml', 'ini', 'cfg', 'conf', 'env', 'properties',
    'sqlite', 'db3', 'sqlite3', 'mdb', 'accdb', 'frm', 'myd', 'myi', 'ibd',
    
    # Server Names (from your essays)
    'sitaserver4', 'ailccualhsv001', 'aildelccposce01', 'aildelccpdb01',
    'webserver3',
    
    # People Names
    'dmitry', 'volkov', 'nikita', 'rostovcev', 'dmitry volkov', 'nikita rostovcev',
    
    # Campaign Names
    'colunmtk', 'columntk', 'columnTK', 'ColunmTK',
    
    # Other Terms
    'vis-à-vis', 'modus operandi', 'workstation', 'plaintext', 'device', 'host',
    'endpoint', 'node', 'client', 'peer', 'cluster', 'cache', 'buffer', 'stack',
    'heap', 'queue', 'thread', 'process', 'memory', 'cpu', 'gpu', 'disk', 'drive',
    'storage', 'raid', 'ssd', 'hdd', 'nvme', 'sata', 'sas', 'scsi', 'ide', 'pata',
    'usb', 'thunderbolt', 'firewire', 'pcie', 'pci', 'isa', 'agp', 'dvi', 'hdmi',
    'displayport', 'vga', 'svga', 'bluetooth', 'ble', 'zigbee', 'zwave', 'lora',
    'lorawan', 'sigfox', 'nb-iot', 'lte-m', '5g', '4g', '3g', 'gsm', 'cdma',
    'umts', 'hspa', 'lte', 'advanced', 'modem', 'router', 'switch', 'access point',
    'repeater', 'extender', 'mesh', 'sd-wan', 'wan', 'lan', 'wlan', 'man', 'pan',
    'san', 'nas', 'das',
    
    # Compliance & Standards
    'gdpr', 'hipaa', 'pci', 'dss', 'sox', 'iso', '27001', '27002', '27005',
    '27017', '27018', '27701', 'nist', 'csf', '800-53', '800-171', 'cis',
    'controls', 'cobit', 'itil', 'togaf', 'zachman', 'sabsa', 'octave', 'fair',
    '22301', '22313', '22321', 'soc2', 'iso27001', 'pci-dss',
    
    # Cryptocurrency
    'bitcoin', 'ethereum', 'crypto', 'currency', 'defi', 'nft', 'dao', 'smart contract',
    'solidity', 'viper', 'yul', 'move', 'cairo', 'circom', 'zk', 'snark', 'zkproof',
    'zksync', 'starkware', 'polygon', 'avalanche', 'solana', 'cardano', 'polkadot',
    'kusama', 'cosmos', 'atom', 'near', 'protocol', 'labs', 'alameda', 'research',
    'ftx', 'binance', 'coinbase', 'kraken', 'bitfinex', 'bitstamp', 'gemini',
    'blockfi', 'celsius', 'nexo', 'ledger', 'trezor', 'coldcard', 'bitbox',
    'keepkey', 'ellipal', 'keystone', 'foundation',
    
    # Incident Response
    'ir', 'incident', 'response', 'csirt', 'cert', 'ccdc', 'soc', 'noc', 'msp',
    'mssp', 'edr', 'xdr', 'mdr', 'ndr', 'siem', 'soar', 'playbook', 'runbook',
    'triage', 'containment', 'eradication', 'recovery', 'lessons learned',
    'postmortem', 'root cause', 'analysis', 'forensics', 'disk forensic',
    'memory forensic', 'network forensic', 'mobile forensic', 'cloud forensic',
    'malware analysis', 'reverse engineering', 'sandbox', 'cuckoo', 'joe',
    'anyrun', 'hybrid analysis', 'virustotal',
    
    # Threat Intelligence
    'cti', 'threat intel', 'intelligence', 'feed', 'indicator', 'observable',
    'stix', 'taxii', 'openioc', 'maec', 'cybox', 'veris', 'lockheed martin',
    'pre', 'd3fend', 'capec', 'cwe', 'cve', 'nvd', 'osvdb', 'exploit db',
    'packet storm', 'security focus', 'threatpost', 'bleepingcomputer',
    'krebsonsecurity', 'schneier', 'troy hunt', 'have i been pwned',
    
    # Social Engineering
    'spear', 'whaling', 'shoulder surfing', 'dumpster diving', 'usb drop',
    'evil maid', 'rubber ducky', 'bash bunny', 'lan turtle', 'wifi pineapple',
    'hak5', 'flipper zero', 'proton mail', 'tutanota', 'signal', 'telegram',
    'threema', 'wire', 'session', 'briar', 'ricochet', 'tox',
    
    # Hardware & IoT
    'iot', 'internet of things', 'embedded', 'firmware', 'rtos', 'arduino',
    'raspberrypi', 'raspberry pi', 'beaglebone', 'teensy', 'esp8266', 'esp32',
    'nrf24l01', 'rfid', 'nfc',
}

# ================= HELPER FUNCTION ================= #
def is_technical_term(word):
    """Check if word/phrase should be skipped (technical term, proper noun, etc.)"""
    if not word:
        return True
    
    wl = word.lower().strip('.,!?;:"\'()[]{}')
    
    # Empty or very short words
    if len(wl) <= 2:
        return True
    
    # Check exact match in whitelist
    if wl in WHITELIST:
        return True
    
    # Check if starts with capital (proper noun - company, person, place)
    if word[0].isupper():
        return True
    
    # Check for common technical patterns
    tech_patterns = [
        r'^apt\d+$',                    # apt41, apt28
        r'^\d+\.\d+\.\d+\.\d+$',        # IP addresses
        r'^[a-f0-9]{32,}$',             # Hashes
        r'^0x[a-f0-9]+$',               # Hex values
        r'^[a-z]+\.[a-z]+$',            # Domains
        r'^\w+[-_]\w+$',                # Hyphenated terms
        r'^\w+ware$',                   # -ware suffix
        r'^\w+tech$',                   # -tech suffix
        r'^cyber\w*$',                  # cyber* prefix
    ]
    
    import re
    for pattern in tech_patterns:
        if re.match(pattern, word, re.IGNORECASE):
            return True
    
    # Very long words (25+ chars) - often technical
    if len(wl) >= 25:
        return True
    
    return False

# ================= MAIN FUNCTION ================= #
def language_quality_analysis(text):
    """
    Detects spelling, grammar, and punctuation errors.
    Accurate - catches real errors, ignores technical terms.
    """
    text = str(text)
    matches = tool.check(text)
    
    spelling_errors = 0
    grammar_errors = 0
    misspelled_words = []
    grammar_issues = []
    
    for match in matches:
        msg = str(match.message).lower()
        
        # Skip style suggestions
        if any(skip in msg for skip in ['consider', 'style', 'typography', 'whitespace', 'quotation', 'bracket', 'dash']):
            continue
        
        # Get flagged word
        flagged_word = ""
        try:
            offset = getattr(match, 'offset', None)
            length = getattr(match, 'errorLength', getattr(match, 'error_length', None))
            if offset is not None and length is not None:
                flagged_word = text[offset:offset + length]
        except:
            pass
        
        # ✅ Skip technical terms
        if flagged_word and is_technical_term(flagged_word):
            continue
        
        # Get rule ID
        rule_id = ""
        try:
            rule_id = str(getattr(match, 'ruleId', getattr(match, 'rule_id', getattr(match, 'getRuleId', ''))))
        except:
            pass
        
        # Categorize
        is_spelling = (
            'MORFOLOGIK' in rule_id or
            'spell' in msg or
            'possible spelling' in msg or
            'misspelling' in msg or
            'typo' in msg
        )
        
        if is_spelling:
            spelling_errors += 1
            if flagged_word and flagged_word.strip() and flagged_word not in misspelled_words:
                misspelled_words.append(flagged_word.strip())
        else:
            grammar_errors += 1
            if len(grammar_issues) < 10:
                grammar_issues.append(str(match.message))
    
    # Punctuation
    punctuation_errors = text.count('..') + text.count(',,') + text.count('??') + text.count('!!') + text.count('  ')
    
    return {
        "spelling_errors": spelling_errors,
        "misspelled_words": misspelled_words[:10],
        "grammar_errors": grammar_errors,
        "grammar_issues": grammar_issues,
        "punctuation_errors": punctuation_errors,
        "total_errors": spelling_errors + grammar_errors + punctuation_errors
    }