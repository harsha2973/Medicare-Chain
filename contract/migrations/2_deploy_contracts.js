const HealthCareStore = artifacts.require("HealthCareStore");

module.exports = async function (deployer, network, accounts) {
  const owner = accounts[0]; // 👈 default owner (first account in Ganache)
  await deployer.deploy(HealthCareStore, owner);
};
