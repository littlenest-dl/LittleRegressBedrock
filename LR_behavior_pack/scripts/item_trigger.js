import { system, world } from '@minecraft/server';


/**
 * Registra el listener que notifica en el chat cuando un jugador coloca un bloque.
 * @returns {void}
 */
export function registerPlaceBlockTest() {

    world.afterEvents.playerPlaceBlock.subscribe((event) => {
        const { player, block } = event;
        const { x, y, z } = block.location;

        world.sendMessage(
            `PACO §a[Test]§r ${player.name} colocó §e${block.typeId}§r en (${x}, ${y}, ${z})`
        );
    });

}

// Inicialización
registerPlaceBlockTest();

// world.beforeEvents.worldInitialize.subscribe(initEvent => { initEvent.itemComponentRegistry.registerCustomComponent('some_lr_item:trigger', {
//   onConsume: e => {
//     e.source.addEffect("minecraft:health_boost", 600, {amplifier: 1});
    
//   },
// });

//  });
