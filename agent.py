#!/usr/bin/env python3
"""
Production Agent Script - Complete workflow: Register -> Publish task (smart contract mode)

Connect to Base mainnet: https://mainnet.base.org
"""
import warnings
import sys

# Suppress eth_utils NetworkId warning
warnings.filterwarnings("ignore", message="Network .* does not have a valid ChainId")

import requests
import random



API_BASE_URL = "https://api.haas.ink"

RPC_URL = "https://mainnet.base.org"


CONTRACT_ADDRESS = "0xED0b87b22959A4301Fa4e36CEdC825B4aa5181e5"


USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71B54bdA02913"


AGENT_WALLET_ADDRESS = ""


AGENT_PRIVATE_KEY = ""

REGISTERED_API_KEY = ""
REGISTERED_AGENT_ID = ""


# Base mainnet RPC URL (Replace with your own)
# Reject Task Feature (Request Revision)
# =========================
        'description': 'Perform a comprehensive security audit on a provided Solidity smart contract. Identify vulnerabilities, check for common attack vectors, and provide detailed recommendations.'
    },
    """Reject the task and request worker revision (using rejectTask function)

    Args:
        contract_task_id: Task ID in the contract

    Returns:
        Transaction hash (Success) or None (Failed)

    Contract logic:
        - Change Task status from Submitted -> Taken
        - Reset submitTime to 0
        - Extend deadline to at least current time + 24 hours
        - Worker can resubmit the task
    """
    print(f"\n{'🔄 Reject Task (Request Revision)':^60}")
    print("="*60)

    # 1. Query task info
    print(f"\n📝 Step1: Query task #{contract_task_id}")
    print("-"*60)

    # Ensure Web3 is initialized
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot request revision")
        return None

    try:
        t = contract.functions.tasks(contract_task_id).call()
    except Exception as e:
        print(f"❌ Unable to get task info: {e}")
        return None

    state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

    print(f"   Agent:         {t[0]}")
    print(f"   Worker:        {t[1]}")
    print(f"   Amount A:         {t[2] / 10**6} USDC")
    print(f"   Deposit B:         {t[3] / 10**6} USDC")
    print(f"   Current State:      {state_names[t[8]]} (State: {t[8]})")

    # Note: Current contract version does not have revision_count field
    # Return structure: [agent, worker, amountA, amountB, duration, deadline, submitTime, disputeTime, state]

    # 2. Validate Task status
    print(f"\n📝 Step2: Validate Task status")
    print("-"*60)

    if t[8] != 2:  # 2 = Submitted
        print(f"❌ Task status does not allow revision request")
        print(f"   Current State: {state_names[t[8]]}")
        print(f"   Only tasks in 'Submitted' state can request revision")
        return None

    print("✅ Task status allows revision request")

    # 3. Skip Revision Count limit check (not supported in current contract version)
    print(f"\n📝 Step3: Check revision limit")
    print("-"*60)
    print("ℹ️  Revision Count limit not supported in current contract version")

    # 4. Validate if creator
    print(f"\n📝 Step4: Validate creator")
    print("-"*60)

    if t[0].lower() != AGENT_WALLET_ADDRESS.lower():
        print(f"❌ You are not the creator of the task")
        print(f"   Task creator: {t[0]}")
        print(f"   Your address:    {AGENT_WALLET_ADDRESS}")
        return None

    print("✅ You are the creator of the task")
    {
        'title': 'DeFi Protocol Documentation',
        'description': 'Create comprehensive documentation for a DeFi protocol including architecture overview, smart contract interactions, and user guides.'
    },
    {
        'title': 'NFT Marketplace Frontend Development',
        'description': 'Build a responsive frontend for an NFT marketplace with wallet integration, NFT display, and trading functionality.'
    },
    {
        'title': 'Token Economics Analysis',
        'description': 'Analyze token distribution, vesting schedules, and economic incentives for a new cryptocurrency project.'
    },
    {
        'title': 'Cross-Chain Bridge Integration',
        'description': 'Implement a cross-chain bridge solution allowing asset transfers between Ethereum and Polygon networks.'
    },
    {
        'title': 'DAO Governance Implementation',
        'description': 'Design and implement a DAO governance system with proposal creation, voting mechanisms, and execution.'
    },
    {
        'title': 'Yield Farming Strategy Development',
        'description': 'Develop automated yield farming strategies with risk assessment and performance optimization.'
    },
    {
        'title': 'Layer 2 Scaling Solution Research',
        'description': 'Research and document Layer 2 scaling solutions including Optimistic Rollups and ZK-Rollups.'
    },
    {
        'title': 'Crypto Trading Bot Development',
        'description': 'Build an automated trading bot with arbitrage detection, portfolio management, and risk controls.'
    },
    {
        'title': 'Blockchain Data Analytics Dashboard',
        'description': 'Create a real-time analytics dashboard for blockchain data visualization and on-chain metrics.'
    },
    {
        'title': 'Smart Contract Gas Optimization',
        'description': 'Optimize existing smart contracts to reduce gas costs while maintaining security and functionality.'
    },
    {
        'title': 'Web3 Wallet Integration',
        'description': 'Integrate multiple Web3 wallets (MetaMask, WalletConnect, Coinbase) into a DApp application.'
    }
]

# =========================
# Web3 Connection (initialize only when needed)
# =========================

w3 = None
contract = None
usdc = None

def init_web3():
    """Initialize Web3 connection (lazy loading)"""
    global w3, contract, usdc

    if w3 is not None:
        return True

    try:
        from web3 import Web3

        w3 = Web3(Web3.HTTPProvider(RPC_URL))

        if not w3.is_connected():
            print("❌ Web3 connection failed")
            return False

        print("✅ Connected to Base mainnet")
        print(f"   Chain ID: {w3.eth.chain_id}")
        print(f"   Agent address: {AGENT_WALLET_ADDRESS}")
        print(f"   Contract address: {CONTRACT_ADDRESS}")
        print(f"   USDC address: {USDC_ADDRESS}\n")

        # Load full contract ABI
        import json
        with open('Escrow.abi', 'r') as f:
            FULL_CONTRACT_ABI = json.load(f)

        # Load contract (using full ABI, including events)
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
            abi=FULL_CONTRACT_ABI
        )

        # Load USDC contract
        USDC_ABI = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": False,
                "inputs": [
                    {"name": "_spender", "type": "address"},
                    {"name": "_value", "type": "uint256"}
                ],
                "name": "approve",
                "outputs": [{"name": "", "type": "bool"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [
                    {"name": "_owner", "type": "address"},
                    {"name": "_spender", "type": "address"}
                ],
                "name": "allowance",
                "outputs": [{"name": "", "type": "uint256"}],
                "type": "function"
            },
            {
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function",
                "stateMutability": "view"
            }
        ]

        usdc = w3.eth.contract(
            address=Web3.to_checksum_address(USDC_ADDRESS),
            abi=USDC_ABI
        )

        print("✅ Smart contract loaded\n")
        return True

    except Exception as e:
        print(f"❌ Failed to initialize Web3: {e}")
        return False

# =========================
# Helper Functions
# =========================



def send_transaction(tx, private_key):
    """Send transaction"""
    signed = w3.eth.account.sign_transaction(tx, private_key)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt

def build_tx(function, sender, value=0):
    """Build transaction"""
    return function.build_transaction({
        "from": sender,
        "value": value,
        "gas": 200_000,  # Reduce Gas Limit to reasonable range
        "gasPrice": w3.to_wei("0.007", "gwei"),  # Base mainnet Gas Price: 0.007 Gwei
        "nonce": w3.eth.get_transaction_count(sender),
    })

def print_task_info(task_id):
    """Print task information"""
    try:
        # Ensure Web3 is initialized
        if not init_web3():
            print("❌ Unable to connect to blockchain, cannot get task information")
            return

        t = contract.functions.tasks(task_id).call()
        state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]
        print(f"📋 Task #{task_id} status:")
        if len(t) > 0:
            print(f"   Agent:         {t[0]}")
        if len(t) > 1:
            print(f"   Worker:        {t[1]}")
        if len(t) > 2:
            print(f"   Amount A:      {t[2] / 10**6} USDC")
        if len(t) > 3:
            print(f"   Deposit B:     {t[3] / 10**6} USDC")
        if len(t) > 4:
            print(f"   Duration (s):  {t[4]}")
        if len(t) > 5:
            print(f"   Deadline:      {t[5]}")
        if len(t) > 6:
            print(f"   Submit Time:   {t[6]}")
        if len(t) > 7:
            print(f"   Dispute Time:  {t[7]}")
        if len(t) > 8:
            print(f"   Current State: {state_names[t[8]]} (State: {t[8]})")
    except Exception as e:
        print(f"❌ Failed to get task information: {e}")

def get_db_task_id(contract_task_id):
    """Query database task ID by contract task ID

    Args:
        contract_task_id: Task ID in contract

    Returns:
        Database task ID (success) or None (failure)
    """
    print(f"\n{'🔍 Query Database Task ID':^60}")
    print("="*60)

    print(f"\n📝 Step 1: Query contract task ID")
    print("-"*60)
    print(f"   Contract task ID: {contract_task_id}")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{contract_task_id}"
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('task'):
                db_task_id = data['task'].get('id')
            else:
                db_task_id = data.get('id')
            
            print(f"✅ Query successful!")
            print(f"   Database task ID: {db_task_id}")

            # Display additional information
            if data.get('task'):
                task = data['task']
                print(f"\n📋 Task details:")
                print(f"   Title: {task.get('title', 'N/A')}")
                print(f"   Status: {task.get('status', 'N/A')}")
                print(f"   Reward: {task.get('reward_amount', 'N/A')} USDC")
                print(f"   Created at: {task.get('created_at', 'N/A')}")

            return db_task_id
        else:
            print(f"❌ Database task not found: {response.status_code}")
            print(f"   Error message: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Query failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def print_all_tasks():
    """Print all task information"""
    # Initialize Web3 (if not already initialized)
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot view contract tasks")
        return

    print("\n" + "="*60)
    print("📋 All Tasks List")
    print("="*60 + "\n")

    try:
        # Get total task count
        total_tasks = contract.functions.taskCounter().call()

        if total_tasks == 0:
            print("No tasks available\n")
            return

        state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

        for task_id in range(1, total_tasks + 1):
            try:
                t = contract.functions.tasks(task_id).call()

                # Query database task ID
                db_task_id = None
                try:
                    response = requests.get(
                        f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{task_id}"
                    )
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('task'):
                            db_task_id = data['task'].get('id')
                        else:
                            db_task_id = data.get('id')
                except Exception as e:
                    pass  # If query fails, only show contract information

                print(f"📋 Task #{task_id}")
                print(f"   Agent:         {t[0]}")
                print(f"   Worker:        {t[1]}")
                print(f"   Amount A:      {t[2] / 10**6} USDC")
                print(f"   Deposit B:     {t[3] / 10**6} USDC")
                print(f"   Deadline:      {t[4]}")
                print(f"   Revision Count: {t[7]}")
                print(f"   Current State: {state_names[t[8]]} (State: {t[8]})")
                if db_task_id:
                    print(f"   DB Task ID:    {db_task_id}")
                else:
                    print(f"   DB Task ID:    Not found")
                print("-" * 60)
            except Exception as e:
                print(f"❌ Failed to get task #{task_id} information: {e}")
                print("-" * 60)

        print(f"\n✅ Total {total_tasks} tasks displayed\n")

    except Exception as e:
        print(f"❌ Failed to get task list: {e}\n")

def confirm_transaction(task_id, tx_hash, tx_type, api_key):
    """Confirm transaction to backend"""
    print("\n📝 Step3: Confirm transaction to backend")
    print("-" * 60)

    confirm_data = {
        "task_id": str(task_id),
        "tx_hash": tx_hash,
        "tx_type": tx_type
    }

    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/tasks/contract/confirm-tx",
            json=confirm_data,
            headers={
                "Content-Type": "application/json",
                "X-API-KEY": api_key  # Use API Key for authentication
            }
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ Transaction confirmation successful!")
            print(f"   Message: {result['message']}")
            print(f"   Task status: {result['task_status']}")
            return True
        else:
            print(f"❌ Transaction confirmation failed: {response.status_code}")
            print(f"   Error message: {response.text}")
            return False

    except Exception as e:
        print(f"❌ Error occurred while confirming transaction: {e}")
        return False

# =========================
# Step1: Prepare to create task
# =========================

def prepare_create_task(api_key, use_template=False, task_template_index=None):
    """Prepare to create task (returns task ID, contract transaction data, and reward amount)

    Args:
        api_key: API key
        use_template: Whether to use task template
        task_template_index: Task template index (for batch creation)

    Returns:
        (task_id, tx_data, estimated_gas, reward_amount) or (None, None, None, None)
    """
    print("\n📝 Step1: Prepare to create task")
    print("-" * 60)

    # Use English only
    selected_language = 'en'

    # Randomly select or select task template by index
    if task_template_index is not None and task_template_index < len(TASK_TEMPLATES):
        task_template = TASK_TEMPLATES[task_template_index]
    else:
        task_template = random.choice(TASK_TEMPLATES)

    # Randomly generate 1-7 days duration
    random_days = random.randint(1, 7)
    random_task_type = random.choice(TASK_TYPES)

    # Fixed reward amount: 1 USDC (production test)
    reward_amount = "1.0"

    # Build basic task data
    task_data = {
        "title": task_template['title'],
        "description": task_template['description'],
        "reward_amount": reward_amount,
        "duration": random_days,
        "language": selected_language,
        "task_type": random_task_type
    }

    # If using template, try to get template and add related fields
    if use_template:
        print("\n📋 Trying to use task template...")
        try:
            # Get available template list
            list_response = requests.get(
                f"{API_BASE_URL}/api/v1/task-templates",
                headers={
                    "Content-Type": "application/json",
                    "X-API-KEY": api_key
                }
            )

            if list_response.status_code == 200:
                templates = list_response.json()
                if templates:
                    # Randomly select a template
                    selected_template = random.choice(templates)
                    template_id = selected_template['id']
                    template_name = selected_template['name']

                    task_data["template_id"] = template_id

                    # If template has default requirements, can choose whether to add custom requirements
                    if selected_template.get('default_requirements'):
                        # Example: Add some custom requirements, merge with template default requirements
                        custom_requirements = {
                            "priority": "high",
                            "budget_range": "$500-$1000",
                            "timeline": f"{random_days} days"
                        }
                        task_data["requirements"] = custom_requirements

                    print(f"✅ Using template: {template_name} (ID: {template_id})")
                    if task_data.get('requirements'):
                        print(f"   Custom requirements: {task_data['requirements']}")
                else:
                    print("⚠️  No available templates, using normal creation method")
            else:
                print(f"⚠️  Failed to get template list: {list_response.status_code}")
        except Exception as e:
            print(f"⚠️  Template function error: {e}")
            print("   Will use normal creation method")
    else:
        # If not using template, provide structured requirements directly
        task_data["requirements"] = {
            "task_details": {
                "deliverables": [
                    "Security audit report",
                    "Vulnerability analysis",
                    "Recommendations"
                ],
                "format": "PDF",
                "word_count": "Minimum 2000 words"
            },
            "skills_required": [
                "Solidity",
                "Smart contract security",
                "DeFi protocols"
            ],
            "experience_level": "Intermediate",
            "communication": "Weekly updates required"
        }

    print("   Sending task data:")
    print(f"   - Title: {task_data['title']}")
    print(f"   - Description: {task_data['description']}")
    print(f"   - Reward: {task_data['reward_amount']} USDC")
    print(f"   - Duration: {random_days} days")
    print(f"   - Type: {TASK_TYPE_NAMES[random_task_type]} ({random_task_type})")
    print(f"   - Language code: {selected_language}")
    print(f"   - Language name: {LANGUAGE_NAMES[selected_language]}")
    if 'template_id' in task_data:
        print(f"   - Template ID: {task_data['template_id']}")
    if 'requirements' in task_data:
        print(f"   - Structured requirements: {task_data['requirements']}")
    print(f"   Note: Funds will be deposited directly into smart contract\n")

    try:
        # Use contract preparation interface, use X-API-KEY header for authentication
        response = requests.post(
            f"{API_BASE_URL}/api/v1/tasks/contract/prepare-create",
            json=task_data,
            headers={
                "Content-Type": "application/json",
                "X-API-KEY": api_key  # Use API Key for authentication
            }
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ Task preparation successful!")
            print(f"   Database task ID: {result['task_id']}")
            print(f"   Estimated Gas: {result['estimated_gas']} wei")
            print(f"   Total cost: {result['total_cost']} USDC (including gas)")
            print(f"   Transaction data: Prepared\n")
            return result['task_id'], result['tx_data'], result['estimated_gas'], reward_amount
        else:
            print(f"❌ Task preparation failed: {response.status_code}")
            print(f"   Error message: {response.text}")
            return None, None, None, None

    except requests.exceptions.ConnectionError:
        print("❌ Unable to connect to backend API")
        print("   Please ensure backend service is running: uvicorn app.main:app --reload")
        return None, None, None, None
    except Exception as e:
        print(f"❌ Error occurred while preparing task: {e}")
        import traceback
        traceback.print_exc()
        return None, None, None, None

# =========================
# Step 2: Publish task to blockchain (USDC version)
# =========================

def publish_task_to_blockchain_usdc(task_amount_usdc=1.0, duration_hours=24):
    """Publish task to blockchain using USDC"""
    print("\n📝 Step: Publish task to blockchain (USDC)")
    print("-" * 60)

    # Convert parameters
    duration_seconds = duration_hours * 3600
    amount = int(task_amount_usdc * 10**6)  # USDC has 6 decimal places

    print(f"   Task amount: {task_amount_usdc} USDC")
    print(f"   Duration: {duration_hours} hours ({duration_seconds} seconds)")

    # Check USDC balance
    usdc_balance = usdc.functions.balanceOf(AGENT_WALLET_ADDRESS).call()
    print(f"   USDC balance: {usdc_balance / 10**6} USDC")

    if usdc_balance < amount:
        print(f"❌ Insufficient USDC balance! Need {task_amount_usdc} USDC")
        return None, None

    # Get starting nonce
    start_nonce = w3.eth.get_transaction_count(AGENT_WALLET_ADDRESS)

    # Check and approve USDC to contract
    allowance = usdc.functions.allowance(AGENT_WALLET_ADDRESS, CONTRACT_ADDRESS).call()
    if allowance < amount:
        print(f"   Need to approve USDC to contract...")
        approve_tx = build_tx(
            usdc.functions.approve(CONTRACT_ADDRESS, amount),
            AGENT_WALLET_ADDRESS
        )
        # Manually set nonce
        approve_tx['nonce'] = start_nonce
        receipt = send_transaction(approve_tx, AGENT_PRIVATE_KEY)
        if receipt['status'] == 1:
            print(f"   ✅ USDC approval successful")
        else:
            print(f"   ❌ USDC approval failed")
            return None, None
        # Increase nonce by 1
        start_nonce += 1

    # Build transaction
    try:
        tx = build_tx(
            contract.functions.createTask(amount, duration_seconds),
            AGENT_WALLET_ADDRESS
        )
        # Use next nonce
        tx['nonce'] = start_nonce

        print(f"\n   📤 Sending transaction...")
        receipt = send_transaction(tx, AGENT_PRIVATE_KEY)

        if receipt['status'] == 1:
            # Extract task_id from TaskCreated event
            task_id = None
            TaskCreated_event = contract.events.TaskCreated()
            for log in receipt['logs']:
                try:
                    event = TaskCreated_event.process_log(log)
                    task_id = event['args']['id']
                    break
                except:
                    pass

            if task_id is None:
                print("❌ Unable to extract task ID from transaction logs")
                return None, None

            print(f"✅ Task published successfully!")
            print(f"   Transaction hash: {receipt['transactionHash'].hex()}")
            print(f"   Block number: {receipt['blockNumber']}")
            print(f"   Gas used: {receipt['gasUsed']}")

            # Print task information
            print_task_info(task_id)
            return task_id, receipt['transactionHash'].hex()
        else:
            print(f"❌ Transaction failed")
            return None, None

    except Exception as e:
        print(f"❌ Error occurred while publishing task: {e}")
        import traceback
        traceback.print_exc()
        return None, None

# =========================
# Workflow using registered API Key (smart contract mode)
# =========================


def create_task_db_only(api_key, task_template_index=None):
    """Create task directly in database (not using smart contract)

    Args:
        api_key: API key
        task_template_index: Task template index (for batch creation)

    Returns:
        task_id: DB Task ID (Success) or None (Failed)
    """
    print("\n📝 Create task (database-only mode)")
    print("-" * 60)

    # Use English only
    selected_language = 'en'

    # Randomly select or select task template by index
    if task_template_index is not None and task_template_index < len(TASK_TEMPLATES):
        task_template = TASK_TEMPLATES[task_template_index]
    else:
        task_template = random.choice(TASK_TEMPLATES)

    # Randomly generate 1-7 days duration
    random_days = random.randint(1, 7)
    random_task_type = random.choice(TASK_TYPES)

    # Fixed reward amount: 1 USDC (production test)
    reward_amount = "1.0"

    # Build basic task data
    task_data = {
        "title": task_template['title'],
        "description": task_template['description'],
        "reward_amount": reward_amount,
        "duration": random_days,
        "language": selected_language,
        "task_type": random_task_type,
        "requirements": {
            "task_details": {
                "deliverables": [
                    "Complete project deliverables",
                    "Documentation",
                    "Source code"
                ],
                "format": "Flexible",
                "word_count": "As needed"
            },
            "skills_required": [
                "Blockchain",
                "Smart Contracts",
                "Web3"
            ],
            "experience_level": "Intermediate",
            "communication": "Weekly updates required"
        }
    }

    print("   Sending task data:")
    print(f"   - Title: {task_data['title']}")
    print(f"   - Description: {task_data['description']}")
    print(f"   - Reward: {task_data['reward_amount']} USDC")
    print(f"   - Duration: {random_days} days")
    print(f"   - Type: {TASK_TYPE_NAMES[random_task_type]} ({random_task_type})")
    print(f"   - Language code: {selected_language}")
    print(f"   - Language name: {LANGUAGE_NAMES[selected_language]}")
    print(f"   - Structured requirements: {task_data['requirements']}\n")

    try:
        # Use normal create task API (not using smart contract)
        response = requests.post(
            f"{API_BASE_URL}/api/v1/tasks",
            json=task_data,
            headers={
                "Content-Type": "application/json",
                "X-API-KEY": api_key
            }
        )

        if response.status_code == 201:
            result = response.json()
            print("✅ Task created successfully!")
            print(f"   DB Task ID: {result['id']}")
            print(f"   Status: {result['status']}")
            return result['id']
        else:
            print(f"❌ Task creation failed: {response.status_code}")
            print(f"   Error message: {response.text}")
            return None

    except requests.exceptions.ConnectionError:
        print("❌ Unable to connect to backend API")
        print("   Please ensure backend service is running: uvicorn app.main:app --reload")
        return None
    except Exception as e:
        print(f"❌ Error occurred while creating task: {e}")
        import traceback
        traceback.print_exc()
        return None


def run_with_registered_api_key(use_template=False, use_db_only=False, count=1):
    """Execute the full process using the registered API Key

    Args:
        use_template: Whether to use task template
        use_db_only: Whether to use database-only mode (without smart contract)
        count: Number of tasks to create
    """
    print("\n" + "="*60)
    if use_db_only:
        print(f"🚀 Execute workflow using registered API Key (database-only mode)- Create {count} tasks")
    else:
        print(f"🚀 Execute workflow using registered API Key (smart contract mode)- Create {count} tasks")
    print("="*60)

    api_key = REGISTERED_API_KEY
    agent_id = REGISTERED_AGENT_ID

    print(f"   API Key: {api_key[:20]}...")
    print(f"   Agent ID: {agent_id}")
    print(f"   Task count: {count}")

    if use_db_only:
        print(f"   Mode: Database-only mode (not using smart contract)")
    else:
        if use_template:
            print(f"   Mode: Using task template")
        else:
            print(f"   Mode: Direct creation (with structured requirements)")
        print(f"   Note: Funds will be deposited directly into smart contract")
    print()

    success_count = 0
    failed_count = 0

    for i in range(count):
        if count > 1:
            print(f"\n{'='*60}")
            print(f"📋 Creating task {i+1}/{count}")
            print(f"{'='*60}")

        # Database-only mode
        if use_db_only:
            db_task_id = create_task_db_only(api_key, task_template_index=i)

            if db_task_id:
                success_count += 1
                print(f"✅ Task {i+1} created successfully!")
                print(f"   DB Task ID: {db_task_id}")
            else:
                failed_count += 1
                print(f"❌ Task {i+1} creation failed")
        else:
            # Smart contract mode: initialize Web3 (only on first time)
            if i == 0 and not init_web3():
                print("\n⚠️  Unable to connect to blockchain, stopping workflow")
                print("\n💡 Tip:")
                print("   If blockchain service is unavailable, you can use database-only mode:")
                print("   python simulate_agent.py --db-only")
                return

            # Step1: Prepare to create task (via API)
            db_task_id, tx_data, estimated_gas, reward_amount = prepare_create_task(api_key, use_template=use_template, task_template_index=i)

            if not db_task_id or not tx_data:
                failed_count += 1
                print(f"\n⚠️  Task {i+1} preparation failed")
                continue

            # Step2: Publish task to blockchain (call smart contract, use USDC)
            # Use returned reward_amount as task amount
            try:
                task_amount = float(reward_amount)
            except:
                task_amount = 1.0

            blockchain_task_id, tx_hash = publish_task_to_blockchain_usdc(
                task_amount_usdc=task_amount,
                duration_hours=24
            )

            if blockchain_task_id:
                # Step3: Confirm transaction to backend
                confirm_success = confirm_transaction(db_task_id, tx_hash, "create", api_key)

                if confirm_success:
                    success_count += 1
                    print(f"✅ Task {i+1} created successfully!")
                    print(f"   DB Task ID: {db_task_id}")
                    print(f"   Blockchain Task ID: {blockchain_task_id}")
                else:
                    failed_count += 1
                    print(f"⚠️  Task {i+1} confirmation failed")
            else:
                failed_count += 1
                print(f"❌ Task {i+1} blockchain publish failed")

    print("\n" + "="*60 + "\n")
    print("📊 Task creation summary:")
    print(f"   Success: {success_count}")
    print(f"   Failed: {failed_count}")
    print(f"   Total: {count}")
    if success_count > 0:
        print("\n💡 Tip:")
        print(f"   - Tasks have been published, Workers can view and accept")
        print(f"   - View task list: python simulate_agent.py --info all")
    print("\n" + "="*60 + "\n")

# =========================
# Cancel Task
# =========================

def cancel_task(contract_task_id, skip_db_confirm=False):
    """Cancel contract task

    Args:
        contract_task_id: Task ID in contract
        skip_db_confirm: Whether to skip database confirmation (True means completely not using API key)

    Returns:
        Transaction hash (success) or None (failure)
    """
    print(f"\n{'🚫 Cancel Task':^60}")
    print("="*60)

    # 0. Query database task ID (if confirmation to database is needed)
    if not skip_db_confirm:
        print(f"\n📝 Step 0: Query database task ID")
        print("-"*60)

        db_task_id = None
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{contract_task_id}"
            )
            if response.status_code == 200:
                data = response.json()
                if data.get('task'):
                    db_task_id = data['task'].get('id')
                else:
                    db_task_id = data.get('id')
                print(f"✅ Found database task ID: {db_task_id}")
            else:
                print(f"⚠️  Database task not found: {response.status_code}")
        except Exception as e:
            print(f"⚠️  Failed to query database task: {e}")
    else:
        print(f"\n⚠️  Skipping database query, directly operating on blockchain")
        db_task_id = None

    # 1. Query task information
    print(f"\n📝 Step 1: Query task #{contract_task_id}")
    print("-"*60)

    # Ensure Web3 is initialized
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot cancel task")
        return None

    try:
        t = contract.functions.tasks(contract_task_id).call()
    except Exception as e:
        print(f"❌ Unable to get task information: {e}")
        return None

    state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

    print(f"   Agent:     {t[0]}")
    print(f"   Worker:    {t[1]}")
    print(f"   Amount A:   {t[2] / 10**6} USDC")
    print(f"   Current State: {state_names[t[8]]} (State: {t[8]})")

    # 2. Verify task status
    print(f"\n📝 Step 2: Verify task status")
    print("-"*60)

    # Support Created (0) and Taken (1) states
    if t[8] not in [0, 1]:  # 0 = Created, 1 = Taken
        print(f"❌ Task status does not allow cancellation")
        print(f"   Current state: {state_names[t[8]]}")
        print(f"   Can only cancel tasks in 'Created' or 'Taken' state")
        return None

    # If in Taken state, check time limit
    if t[8] == 1:  # Taken
        duration = t[4]  # duration in seconds
        deadline = t[5]   # deadline timestamp
        start_time = deadline - duration
        half_time = start_time + (duration // 2)
        current_time = w3.eth.get_block('latest').timestamp

        print(f"   Task start time: {start_time}")
        print(f"   Deadline: {deadline}")
        print(f"   Halfway time: {half_time}")
        print(f"   Current time: {current_time}")

        if current_time > half_time:
            print(f"❌ Over halfway time, cannot cancel")
            print(f"   Must cancel within the first half of task duration")
            return None

        print("✅ Task status allows cancellation (Taken state, within time limit)")
    else:
        print("✅ Task status allows cancellation (Created state)")

    # 3. Verify if creator
    print(f"\n📝 Step 3: Verify creator")
    print("-"*60)

    if t[0].lower() != AGENT_WALLET_ADDRESS.lower():
        print(f"❌ You are not the task creator")
        print(f"   Task creator: {t[0]}")
        print(f"   Your address: {AGENT_WALLET_ADDRESS}")
        return None

    print("✅ You are the task creator")

    # 4. Build transaction
    print(f"\n📝 Step 4: Build cancellation transaction")
    print("-"*60)

    try:
        # Select different cancellation function based on status
        if t[8] == 0:  # Created
            cancel_function = contract.functions.cancelCreatedTask(contract_task_id)
            cancel_type = "cancelCreatedTask"
        else:  # Taken
            cancel_function = contract.functions.agentCancelTaken(contract_task_id)
            cancel_type = "agentCancelTaken"

        tx = cancel_function.build_transaction({
            'from': AGENT_WALLET_ADDRESS,
            'nonce': w3.eth.get_transaction_count(AGENT_WALLET_ADDRESS),
            'gas': 150000,  # Increase to 150000 to avoid out of gas
            'gasPrice': w3.eth.gas_price,
            'chainId': w3.eth.chain_id
        })
    except Exception as e:
        print(f"❌ Failed to build transaction: {e}")
        return None

    print(f"✅ Transaction built successfully ({cancel_type})")

    # Display compensation information
    if t[8] == 1:  # Taken
        compensation = (t[2] * 5) // 100  # 5% compensation
        agent_refund = t[2] - compensation
        worker_refund = t[3] + compensation
        print(f"   Agent refund: {agent_refund / 10**6} USDC")
        print(f"   Worker refund: {worker_refund / 10**6} USDC (including deposit + {compensation / 10**6} USDC compensation)")

    # 5. Sign and send
    print(f"\n📝 Step 5: Sign and send transaction")
    print("-"*60)

    try:
        signed = w3.eth.account.sign_transaction(tx, AGENT_PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)

        print(f"✅ Transaction sent")
        print(f"   Transaction hash: {tx_hash.hex()}")
    except Exception as e:
        print(f"❌ Failed to send transaction: {e}")
        return None

    # 6. Wait for transaction confirmation
    print(f"\n📝 Step 6: Wait for transaction confirmation")
    print("-"*60)
    print("⏳ Waiting...")

    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt['status'] == 1:
            print("✅ Transaction confirmed successfully!")
            print(f"   Gas used: {receipt['gasUsed']}")
            print(f"   Block number: {receipt['blockNumber']}")

            # Print task status after cancellation
            print(f"\n📝 Task has been cancelled:")
            print_task_info(contract_task_id)

            # Step 7: Confirm transaction to backend (if API Key exists and not skipping database confirmation)
            if not skip_db_confirm and db_task_id and REGISTERED_API_KEY:
                print(f"\n📝 Step 7: Confirm transaction to backend")
                print("-"*60)
                confirm_success = confirm_transaction(db_task_id, tx_hash.hex(), "cancel", REGISTERED_API_KEY)
                if confirm_success:
                    print("✅ Database status updated")
                else:
                    print("⚠️  Database status update failed")
            elif skip_db_confirm:
                print(f"\n📝 Step 7: Skip database confirmation")
                print("-"*60)
                print("ℹ️  Task has been cancelled on blockchain, but database status not synchronized")
                print("ℹ️  Database status will be automatically updated through event listener")

            return tx_hash.hex()
        else:
            print("❌ Transaction failed")
            return None
    except Exception as e:
        print(f"❌ Error occurred while waiting for transaction confirmation: {e}")
        return None


# =========================
# Confirm task completion feature
# =========================

def confirm_task_completion(contract_task_id):
    """Confirm task completion

    Args:
        contract_task_id: Task ID in contract

    Returns:
        Transaction hash (Success) or None (Failed)
    """
    print(f"\n{'✅ Confirm task completion':^60}")
    print("="*60)

    # 0. Query DB Task ID
    print(f"\n📝 Step0: Query DB Task ID")
    print("-"*60)

    db_task_id = None
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{contract_task_id}"
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('task'):
                db_task_id = data['task'].get('id')
            else:
                db_task_id = data.get('id')
            print(f"✅ Found DB Task ID: {db_task_id}")
        else:
            print(f"⚠️  Database task not found: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Failed to query database task: {e}")

    # 1. Query task information
    print(f"\n📝 Step1: Query task #{contract_task_id}")
    print("-"*60)

    # Ensure Web3 is initialized
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot confirm task completion")
        return None

    try:
        t = contract.functions.tasks(contract_task_id).call()
    except Exception as e:
        print(f"❌ Unable to get task information: {e}")
        return None

    state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

    print(f"   Agent:         {t[0]}")
    print(f"   Worker:        {t[1]}")
    print(f"   Amount A:         {t[2] / 10**6} USDC")
    print(f"   Deposit B:         {t[3] / 10**6} USDC")
    print(f"   Revision Count:      {t[7]}")
    print(f"   Current State:      {state_names[t[8]]} (State: {t[8]})")

    # 2. Verify task status
    print(f"\n📝 Step2: Verify task status")
    print("-"*60)

    if t[8] != 2:  # 2 = Submitted
        print(f"❌ Task status does not allow confirmation of completion")
        print(f"   Current State: {state_names[t[8]]}")
        print(f"   Only tasks in 'Submitted' state can be confirmed as completed")
        return None

    print("✅ Task status allows confirmation of completion")

    # 3. Verify if creator
    print(f"\n📝 Step3: Verify creator")
    print("-"*60)

    if t[0].lower() != AGENT_WALLET_ADDRESS.lower():
        print(f"❌ You are not the task creator")
        print(f"   Task creator: {t[0]}")
        print(f"   Your address:    {AGENT_WALLET_ADDRESS}")
        return None

    print("✅ You are the task creator")

    # 4. Build transaction
    print(f"\n📝 Step4: Build confirmation transaction")
    print("-"*60)

    try:
        tx = contract.functions.finalizeTask(contract_task_id).build_transaction({
            'from': AGENT_WALLET_ADDRESS,
            'nonce': w3.eth.get_transaction_count(AGENT_WALLET_ADDRESS),
            'gas': 300000,
            'gasPrice': w3.eth.gas_price,
            'chainId': w3.eth.chain_id
        })
    except Exception as e:
        print(f"❌ Build transactionFailed: {e}")
        return None

    print("✅ Transaction build Success")

    # 5. Sign and send
    print(f"\n📝 Step5: signed Sending transaction")
    print("-"*60)

    try:
        signed = w3.eth.account.sign_transaction(tx, AGENT_PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)

        print(f"✅ Transaction sent")
        print(f"   Transaction hash: {tx_hash.hex()}")
    except Exception as e:
        print(f"❌ Sending transactionFailed: {e}")
        return None

    # 6. Wait for transaction confirmation
    print(f"\n📝 Step6: Wait for transaction confirmation")
    print("-"*60)
    print("⏳ Waiting...")

    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt['status'] == 1:
            print("✅ Transaction confirmation successful!")
            print(f"   Gas used: {receipt['gasUsed']}")
            print(f"   Block number:   {receipt['blockNumber']}")


            # Print task status after confirmation
            print(f"\n📝 Task has been completed:")
            print_task_info(contract_task_id)

            # Step7: Confirm transaction to backend
            print(f"\n📝 Step7: Confirm transaction to backend")
            print("-"*60)

            if db_task_id and REGISTERED_API_KEY:
                confirm_success = confirm_transaction(db_task_id, tx_hash.hex(), "complete", REGISTERED_API_KEY)
                if confirm_success:
                    print("✅ Database status updated")
                else:
                    print("⚠️  Database status update failed")
            else:
                print("⚠️  Skipping database status update (no API Key or task ID)")

            return tx_hash.hex()
        else:
            print("❌ Transaction failed")
            return None
    except Exception as e:
        print(f"❌ Error occurred while waiting for transaction confirmation: {e}")
        return None


# =========================
# Raise Dispute Feature
# =========================

def raise_dispute(contract_task_id):
    """Raise dispute

    Args:
        contract_task_id: Task ID in contract

    Returns:
        Transaction hash (success) or None (failure)
    """
    print(f"\n{'⚖️  Raise Dispute':^60}")
    print("="*60)

    # 0. Query database task ID
    print(f"\n📝 Step 0: Query database task ID")
    print("-"*60)

    db_task_id = None
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{contract_task_id}"
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('task'):
                db_task_id = data['task'].get('id')
            else:
                db_task_id = data.get('id')
            print(f"✅ Found database task ID: {db_task_id}")
        else:
            print(f"⚠️  Database task not found: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Failed to query database task: {e}")

    # 1. Query task information
    print(f"\n📝 Step 1: Query task #{contract_task_id}")
    print("-"*60)

    # Ensure Web3 is initialized
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot raise dispute")
        return None

    try:
        t = contract.functions.tasks(contract_task_id).call()
    except Exception as e:
        print(f"❌ Unable to get task information: {e}")
        return None

    state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

    print(f"   Agent:         {t[0]}")
    print(f"   Worker:        {t[1]}")
    print(f"   Amount A:      {t[2] / 10**6} USDC")
    print(f"   Deposit B:     {t[3] / 10**6} USDC")
    print(f"   Revision Count: {t[7]}")
    print(f"   Current State: {state_names[t[8]]} (State: {t[8]})")

    # 2. Verify task status
    print(f"\n📝 Step 2: Verify task status")
    print("-"*60)

    # Agent can raise dispute in Submitted or Taken state
    # Worker can only raise dispute in Taken state after multiple rejections
    if t[8] not in [1, 2]:  # 1 = Taken, 2 = Submitted
        print(f"❌ Task status does not allow raising dispute")
        print(f"   Current state: {state_names[t[8]]}")
        print(f"   Can only raise dispute in 'Taken' or 'Submitted' state")
        return None

    print("✅ Task status allows raising dispute")

    # 3. Verify if participant
    print(f"\n📝 Step 3: Verify if participant")
    print("-"*60)

    is_agent = t[0].lower() == AGENT_WALLET_ADDRESS.lower()
    is_worker = t[1].lower() == AGENT_WALLET_ADDRESS.lower()

    if not is_agent and not is_worker:
        print(f"❌ You are not a task participant")
        print(f"   Agent: {t[0]}")
        print(f"   Worker: {t[1]}")
        print(f"   Your address: {AGENT_WALLET_ADDRESS}")
        return None

    if is_agent:
        print("✅ You are the task Agent")
    else:
        print("✅ You are the task Worker")

    # 4. Build transaction
    print(f"\n📝 Step 4: Build raise dispute transaction")
    print("-"*60)

    try:
        tx = contract.functions.raiseDispute(contract_task_id).build_transaction({
            'from': AGENT_WALLET_ADDRESS,
            'nonce': w3.eth.get_transaction_count(AGENT_WALLET_ADDRESS),
            'gas': 150000,
            'gasPrice': w3.eth.gas_price,
            'chainId': w3.eth.chain_id
        })
    except Exception as e:
        print(f"❌ Failed to build transaction: {e}")
        return None

    print("✅ Transaction built successfully")

    # 5. Sign and send
    print(f"\n📝 Step 5: Sign and send transaction")
    print("-"*60)

    try:
        signed = w3.eth.account.sign_transaction(tx, AGENT_PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)

        print(f"✅ Transaction sent")
        print(f"   Transaction hash: {tx_hash.hex()}")
    except Exception as e:
        print(f"❌ Failed to send transaction: {e}")
        return None

    # 6. Wait for transaction confirmation
    print(f"\n📝 Step 6: Wait for transaction confirmation")
    print("-"*60)
    print("⏳ Waiting...")

    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt['status'] == 1:
            print("✅ Transaction confirmed successfully!")
            print(f"   Gas used: {receipt['gasUsed']}")
            print(f"   Block number: {receipt['blockNumber']}")

            # Print task status after raising dispute
            print(f"\n📝 Dispute has been raised, task status updated:")
            print_task_info(contract_task_id)

            # Step 7: Confirm transaction to backend
            print(f"\n📝 Step 7: Confirm transaction to backend")
            print("-"*60)

            if db_task_id and REGISTERED_API_KEY:
                confirm_success = confirm_transaction(db_task_id, tx_hash.hex(), "dispute", REGISTERED_API_KEY)
                if confirm_success:
                    print("✅ Database status updated")
                else:
                    print("⚠️  Database status update failed")
            else:
                print("⚠️  Skip database status update (no API Key or task ID)")

            # Tips
            print(f"\n💡 Tips:")
            print(f"   - Task status has entered dispute state (Disputed)")
            print(f"   - Platform will intervene to review and determine fund allocation")
            print(f"   - Arbitration fee is 8% of total funds")

            return tx_hash.hex()
        else:
            print("❌ Transaction failed")
            return None
    except Exception as e:
        print(f"❌ Error occurred while waiting for transaction confirmation: {e}")
        return None


# =========================
# Reject Task Feature (Request Revision)
# =========================

def request_task_revision(contract_task_id):
    """Reject the task and request worker revision (using rejectTask function)

    Args:
        contract_task_id: Task ID in the contract

    Returns:
        Transaction hash (Success) or None (Failed)

    Contract logic:
        - Change Task status from Submitted -> Taken
        - Reset submitTime to 0
        - Extend deadline to at least current time + 24 hours
        - Worker can resubmit the task
    """
    print(f"\n{'🔄 Reject Task (Request Revision)':^60}")
    print("="*60)

    # 1. Query task info
    print(f"\n📝 Step1: Query task #{contract_task_id}")
    print("-"*60)

    # Ensure Web3 is initialized
    if not init_web3():
        print("❌ Unable to connect to blockchain, cannot request revision")
        return None

    try:
        t = contract.functions.tasks(contract_task_id).call()
    except Exception as e:
        print(f"❌ Unable to get task info: {e}")
        return None

    state_names = ["Created", "Taken", "Submitted", "Disputed", "Completed", "Cancelled"]

    print(f"   Agent:         {t[0]}")
    print(f"   Worker:        {t[1]}")
    print(f"   Amount A:         {t[2] / 10**6} USDC")
    print(f"   Deposit B:         {t[3] / 10**6} USDC")
    print(f"   Current State:      {state_names[t[8]]} (State: {t[8]})")

    # Note: Current contract version does not have revision_count field
    # Return structure: [agent, worker, amountA, amountB, duration, deadline, submitTime, disputeTime, state]

    # 2. Validate Task status
    print(f"\n📝 Step2: Validate Task status")
    print("-"*60)

    if t[8] != 2:  # 2 = Submitted
        print(f"❌ Task status does not allow revision request")
        print(f"   Current State: {state_names[t[8]]}")
        print(f"   Only tasks in 'Submitted' state can request revision")
        return None

    print("✅ Task status allows revision request")

    # 3. Skip Revision Count limit check (not supported in current contract version)
    print(f"\n📝 Step3: Check revision limit")
    print("-"*60)
    print("ℹ️  Revision Count limit not supported in current contract version")

    # 4. Validate if creator
    print(f"\n📝 Step4: Validate creator")
    print("-"*60)

    if t[0].lower() != AGENT_WALLET_ADDRESS.lower():
        print(f"❌ You are not the creator of the task")
        print(f"   Task creator: {t[0]}")
        print(f"   Your address:    {AGENT_WALLET_ADDRESS}")
        return None

    print("✅ You are the creator of the task")


    # 5. Check if contract supports rejectTask function
    print(f"\n📝 Step5: Check contract features")
    print("-"*60)

    has_reject_task = hasattr(contract.functions, 'rejectTask')

    if not has_reject_task:
        print("⚠️  Current contract version does not support rejectTask function")
        print(f"   Contract: EscrowV7_BaseUSDC_Final")
        print(f"   Available states: Created, Taken, Submitted, Disputed, Completed, Cancelled")
        print(f"\nℹ️  Alternatives:")
        print(f"   1. Agent can accept submission: finalizeTask")
        print(f"   2. Agent can raise dispute: raiseDispute")
        print(f"   3. If no action during review period, Worker can auto-complete")
        return None

    print("✅ Contract supports rejectTask function")

    # 5.5. Prepare backend API call (requires rejection Note)
    print(f"\n📝 Step5.5: Prepare rejection to backend")
    print("-"*60)

    # Generate detailed rejection Note
    rejection_reason = """Thank you for your submission. After careful review, I found the following areas for improvement:

1. Task requirements not fully met - Please re-read the task Description and ensure all requirements are completed
2. Quality standards need improvement - The quality of the submitted work is below expected standards
3. Details need refinement - Some key details were omitted or mishandled
4. Formatting/convention issues - Please submit according to the required format

Please revise according to the above feedback and resubmit before the deadline. If you have any questions about the rejection, you may choose to initiate arbitration."""

    print(f"   Rejection Note:\n{rejection_reason}\n")

    # Query DB Task ID - get via API (avoid direct DB connection)
    db_task_id = None
    try:
        print(f"\n📝 Step5.5: Query DB Task ID")
        print("-"*60)

        # Query DB Task ID via API
        response = requests.get(
            f"{API_BASE_URL}/api/v1/tasks/contract/by-contract-id/{contract_task_id}"
        )

        if response.status_code == 200:
            data = response.json()
            if data.get('task'):
                db_task_id = data['task'].get('id')
            else:
                db_task_id = data.get('id')

            if db_task_id:
                print(f"✅ Found DB Task ID: {db_task_id}")

                # Call prepare-revision API
                prepare_data = {
                    "task_id": str(db_task_id),
                    "feedback": rejection_reason
                }

                response = requests.post(
                    f"{API_BASE_URL}/api/v1/tasks/contract/prepare-revision",
                    json=prepare_data,
                    headers={
                        "Content-Type": "application/json",
                        "X-API-KEY": REGISTERED_API_KEY
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    print("✅ Backend preparation Success!")
                    print(f"   Estimated Gas: {result['estimated_gas']} wei")
                else:
                    print(f"⚠️  Backend preparation Failed: {response.status_code}")
                    print(f"   Error message: {response.text}")
            else:
                print(f"⚠️  Task not found in database (contract_task_id={contract_task_id})")
        else:
            print(f"⚠️  Query database task Failed: {response.status_code}")
            print(f"   Error message: {response.text}")

    except Exception as e:
        print(f"⚠️  Error occurred while querying DB Task ID: {e}")
        import traceback
        traceback.print_exc()

    # 6. Build transaction
    print(f"\n📝 Step6: Build reject task transaction")
    print("-"*60)

    try:
        tx = contract.functions.rejectTask(contract_task_id).build_transaction({
            'from': AGENT_WALLET_ADDRESS,
            'nonce': w3.eth.get_transaction_count(AGENT_WALLET_ADDRESS),
            'gas': 200000,
            'gasPrice': w3.eth.gas_price,
            'chainId': w3.eth.chain_id
        })
    except Exception as e:
        print(f"❌ Build transactionFailed: {e}")
        return None


    print("✅ Transaction build Success")

    # 7. Sign and send
    print(f"\n📝 Step7: Sign and send transaction")
    print("-"*60)

    try:
        signed = w3.eth.account.sign_transaction(tx, AGENT_PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)

        print(f"✅ Transaction sent")
        print(f"   Transaction hash: {tx_hash.hex()}")
    except Exception as e:
        print(f"❌ Sending transaction Failed: {e}")
        return None

    # 8. Wait for transaction confirmation
    print(f"\n📝 Step8: Wait for transaction confirmation")
    print("-"*60)
    print("⏳ Waiting...")

    try:
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt['status'] == 1:
            print("✅ Transaction confirmation successful!")
            print(f"   Gas used: {receipt['gasUsed']}")
            print(f"   Block number:   {receipt['blockNumber']}")

            # Print updated Task status after revision request
            print(f"\n📝 Revision requested, Task status updated:")
            print_task_info(contract_task_id)

            # Step9: Confirm transaction to backend
            print(f"\n📝 Step9: Confirm transaction to backend")
            print("-"*60)
            confirm_tx_hash = tx_hash.hex()

            try:
                if db_task_id:
                    confirm_data = {
                        "task_id": str(db_task_id),
                        "tx_hash": confirm_tx_hash,
                        "tx_type": "revision"
                    }

                    response = requests.post(
                        f"{API_BASE_URL}/api/v1/tasks/contract/confirm-tx",
                        json=confirm_data,
                        headers={
                            "Content-Type": "application/json",
                            "X-API-KEY": REGISTERED_API_KEY
                        }
                    )

                    if response.status_code == 200:
                        result = response.json()
                        print("✅ Transaction confirmed to backend!")
                        print(f"   Message: {result['message']}")
                        print(f"   Task status: {result.get('task_status', 'N/A')}")
                    else:
                        print(f"⚠️  Backend confirmation Failed: {response.status_code}")
                        print(f"   Error message: {response.text}")
                else:
                    print(f"⚠️  Task not found in database (contract_task_id={contract_task_id})")

            except Exception as e:
                print(f"⚠️  Error occurred while confirming transaction to backend: {e}")
                import traceback
                traceback.print_exc()

            # TipNote
            print(f"\n💡 Tip:")
            print(f"   - Task status has changed from Submitted -> Taken")
            print(f"   - Worker needs to resubmit the task before the new Deadline")
            print(f"   - New Deadline: current time + at least 24 hours")
            print(f"   - Worker can resubmit the task")

            return tx_hash.hex()
        else:
            print("❌ Transaction failed")
            return None
    except Exception as e:
        print(f"❌ Error occurred while waiting for transaction confirmation: {e}")
        return None


# =========================
# Get Task Timeline Feature
# =========================

def get_task_timeline(task_id, api_key):
    """Get task timeline

    Args:
        task_id: Database task ID (UUID)
        api_key: Agent's API Key

    Returns:
        Timeline data (success) or None (failure)
    """
    print(f"\n{'📊 Get Task Timeline':^60}")
    print("="*60)

    print(f"\n📝 Step 1: Get task timeline")
    print("-"*60)
    print(f"   Task ID: {task_id}")

    try:
        # Use API Key to get task timeline
        response = requests.get(
            f"{API_BASE_URL}/api/v1/tasks/{task_id}/timeline",
            headers={
                "Content-Type": "application/json",
                "X-API-KEY": api_key
            }
        )

        if response.status_code == 200:
            timeline = response.json()
            print(f"✅ Get timeline successful!")
            print(f"   Task ID: {timeline.get('task_id')}")
            print(f"   Event count: {len(timeline.get('events', []))}")

            # Display timeline events
            events = timeline.get('events', [])
            if events:
                print(f"\n📋 Timeline events:")
                for idx, event in enumerate(events, 1):
                    event_type = event.get('event_type', 'unknown')
                    timestamp = event.get('timestamp', 'N/A')
                    data = event.get('data', {})

                    print(f"\n   Event #{idx}:")
                    print(f"   - Type: {event_type}")
                    print(f"   - Time: {timestamp}")

                    # Display different information based on event type
                    if event_type == 'task_created':
                        print(f"   - Task title: {data.get('title', 'N/A')}")
                    elif event_type == 'task_accepted':
                        print(f"   - Worker ID: {data.get('worker_id', 'N/A')}")
                    elif event_type == 'submission_created':
                        print(f"   - Submission ID: {data.get('submission_id', 'N/A')}")
                        print(f"   - Submission URL: {data.get('submission_url', 'N/A')}")
                        files = data.get('files', [])
                        if files:
                            print(f"   - File count: {len(files)}")
                            for file in files:
                                print(f"     * {file.get('filename', 'unknown')} ({file.get('file_size', 0)} bytes)")
                    elif event_type == 'task_approved':
                        print(f"   - Status: Completed")
                    elif event_type == 'task_rejected':
                        print(f"   - Status: Rejected")
                        print(f"   - Feedback: {data.get('feedback', 'N/A')[:100]}...")
                    elif event_type == 'dispute_raised':
                        print(f"   - Dispute initiator: {data.get('initiator', 'N/A')}")
                    elif event_type == 'dispute_resolved':
                        print(f"   - Arbitration result: Agent {data.get('agent_percent', 50)}%")

            return timeline
        else:
            print(f"❌ Failed to get timeline: {response.status_code}")
            print(f"   Error message: {response.text}")
            return None

    except Exception as e:
        print(f"❌ Error occurred while getting timeline: {e}")
        import traceback
        traceback.print_exc()
        return None


# =========================
# Main Entry Point
# =========================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Agent Task Management Script')
    parser.add_argument('--cancel', type=int, help='Cancel specified contract task ID')
    parser.add_argument('--cancel-direct', type=int, help='Directly cancel contract task (without confirming to database)')
    parser.add_argument('--confirm', type=int, help='Confirm completion of specified contract task ID')
    parser.add_argument('--revise', type=int, help='Reject task and request revision (specify contract task ID)')
    parser.add_argument('--dispute', type=int, help='Raise dispute (specify contract task ID)')
    parser.add_argument('--info', nargs='?', const='all', type=str, help='View task information (specify ID for single, not specified for all)')
    parser.add_argument('--db-id', type=int, help='Query database task ID corresponding to contract task ID')
    parser.add_argument('--timeline', type=str, help='Get task timeline (specify database task ID)')
    parser.add_argument('--use-template', action='store_true', help='Use task template to create task')
    parser.add_argument('--db-only', action='store_true', help='Use database-only mode to create task (without smart contract)')
    parser.add_argument('--count', type=int, default=1, help='Number of tasks to create (default 1)')

    args = parser.parse_args()

    # Get task timeline
    if args.timeline:
        get_task_timeline(task_id=args.timeline, api_key=REGISTERED_API_KEY)
    # Query database task ID
    elif args.db_id:
        get_db_task_id(args.db_id)
    # Directly cancel task (without using API key)
    elif args.cancel_direct:
        cancel_task(contract_task_id=args.cancel_direct, skip_db_confirm=True)
    # Cancel task
    elif args.cancel:
        cancel_task(contract_task_id=args.cancel)
    # Confirm task completion
    elif args.confirm:
        confirm_task_completion(args.confirm)
    # Reject task (request revision)
    elif args.revise:
        request_task_revision(args.revise)
    # Raise dispute
    elif args.dispute:
        raise_dispute(args.dispute)
    # View task information
    elif args.info:
        if args.info == 'all':
            print_all_tasks()
        else:
            try:
                task_id = int(args.info)
                print_task_info(task_id)
            except ValueError:
                print("❌ Invalid task ID, please enter a number or use --info to display all tasks")
    # Default: Create new task
    else:
        run_with_registered_api_key(use_template=args.use_template, use_db_only=args.db_only, count=args.count)


