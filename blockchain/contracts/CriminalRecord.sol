// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title CriminalRecord
 * @dev Stores SHA-256 hashes of criminal record fields on-chain for tamper-proof auditing.
 */
contract CriminalRecord {
    address public owner;

    struct Record {
        bytes32 aadharHash;
        bytes32 crimeTypeHash;
        bytes32 descriptionHash;
        bytes32 crimeDateHash;
        uint256 timestamp;
        address addedBy;
    }

    // Maps Aadhar hash → Record
    mapping(bytes32 => Record) private records;
    bytes32[] public recordKeys;

    event RecordStored(bytes32 indexed aadharHash, uint256 timestamp, address addedBy);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not authorized");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function storeRecord(
        bytes32 _aadharHash,
        bytes32 _crimeTypeHash,
        bytes32 _descriptionHash,
        bytes32 _crimeDateHash
    ) public {
        records[_aadharHash] = Record({
            aadharHash:      _aadharHash,
            crimeTypeHash:   _crimeTypeHash,
            descriptionHash: _descriptionHash,
            crimeDateHash:   _crimeDateHash,
            timestamp:       block.timestamp,
            addedBy:         msg.sender
        });
        recordKeys.push(_aadharHash);
        emit RecordStored(_aadharHash, block.timestamp, msg.sender);
    }

    function getRecord(bytes32 _aadharHash)
        public view
        returns (bytes32, bytes32, bytes32, uint256, address)
    {
        Record memory r = records[_aadharHash];
        return (r.crimeTypeHash, r.descriptionHash, r.crimeDateHash, r.timestamp, r.addedBy);
    }

    function totalRecords() public view returns (uint256) {
        return recordKeys.length;
    }
}
